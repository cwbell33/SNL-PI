import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.dont_write_bytecode = True
import claim_form  # noqa: E402
import cloud_setup  # noqa: E402
import join_form  # noqa: E402
import snl  # noqa: E402
import website  # noqa: E402

SOURCES = ("## Sources\n\n| Claim | Source | Locator | Retrieved | Opened by |\n"
           "| --- | --- | --- | --- | --- |\n| c | s | p1 | 2026-12-04 | ann |\n")
PEOPLE = [{"handle": "ann", "level": "member", "topics": []},
          {"handle": "bo", "level": "domain-reviewer", "topics": ["housing"]},
          {"handle": "cy", "level": "trusted", "topics": []}]
REPO = Path(__file__).resolve().parent.parent
# Fake keys are assembled at run time so this file does not trip the checker itself.
AWS = "AKIA" + "A" * 16


def question(owner="ann", status="internal", extra=""):
    body = "".join(f"## {n}\n\ntext\n\n" for n in snl.SECTIONS["question"])
    return (f"---\ntitle: t\ntype: question\nstatus: {status}\nowner: {owner}\n"
            f"human_cleaned_by: {owner}\npriority: housing\nqueue: foundational\n{extra}---\n{body}{SOURCES}")


def dataset(title="Riders by route", extra=""):
    return (f"---\ntitle: {title}\ntype: dataset\nstatus: internal\nowner: ann\nhuman_cleaned_by: ann\n"
            f"priority: mobility\nlicense: CC0\nretrieved: 2026-12-01\ndata_dictionary: dict.md\n"
            f"cleaning_script: clean.py\n{extra}---\n## Summary\n\nDaily riders by route.\n\n{SOURCES}")


def review(who, role, verdict="pass"):
    rows = "".join(f"| {t} | pass | ok |\n" for t in snl.TENETS)
    return (f"---\nreviewer: {who}\nrole: {role}\nverdict: {verdict}\n---\n## Tenets\n\n"
            f"| Tenet | Result | Reason |\n| --- | --- | --- |\n{rows}")


class Checks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.put("governance/contributors.json", json.dumps({"contributors": PEOPLE}))

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))

    def errors(self, index=True, trusted=None):
        if index:
            self.put("INDEX.md", snl.index_text(self.root))
        return "\n".join(snl.check(self.root, trusted))

    def approved(self, extra=""):
        self.put("approved/q/README.md", question(status="approved", extra="datasets: [d]\n" + extra))
        self.put("approved/q/methodology.md", "".join(f"## {n}\n\ntext\n\n" for n in snl.METHOD_SECTIONS))
        self.put("approved/q/reviews/subject.md", review("bo", "subject"))
        self.put("approved/q/reviews/skeptic.md", review("cy", "skeptic"))

    def cli(self, *argv):
        """Run a command against the test root; return (exit code, output)."""
        buffer = io.StringIO()
        old_out, old_root = sys.stdout, snl.DEFAULT_ROOT
        sys.stdout, snl.DEFAULT_ROOT = buffer, self.root
        code = 0
        try:
            snl.main(list(argv))
        except SystemExit as exc:
            code = exc.code
        finally:
            sys.stdout, snl.DEFAULT_ROOT = old_out, old_root
        return code, buffer.getvalue()

    # Original checks

    def test_good_question_passes(self):
        self.put("library/questions/q/README.md", question())
        self.assertEqual(self.errors(), "")

    def test_unfilled_templates_fail(self):
        for kind, folder in snl.TYPES.items():
            self.put(f"library/{folder}/x-{kind}/README.md",
                     snl.template(kind, {"owner": "ann", "priority": "housing"}))
        found = self.errors()
        for folder in snl.TYPES.values():
            self.assertIn(f"library/{folder}/", found)

    def test_missing_source_fails(self):
        self.put("library/questions/q/README.md", question().replace("| c | s | p1 |", "| c | | p1 |"))
        self.assertIn("source row 1", self.errors())

    def test_unknown_owner_fails(self):
        self.put("library/questions/q/README.md", question(owner="zed"))
        self.assertIn("not in governance", self.errors())

    def test_secret_and_personal_data_fail(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/people.csv", "voter_id,area\n1,2\n")
        self.put("library/questions/q/notes.txt", AWS)
        found = self.errors()
        self.assertIn("personal data", found)
        self.assertIn("key or password", found)

    def test_file_outside_folder_fails(self):
        self.put("library/questions/q/README.md", question(extra="script: ../../../governance/contributors.json\n"))
        self.assertIn("not a file in this folder", self.errors())

    def test_promotion_with_two_reviews_passes(self):
        self.approved()
        self.assertEqual(self.errors(), "")

    def test_self_review_fails(self):
        self.approved()
        self.put("approved/q/reviews/skeptic.md", review("ann", "skeptic"))
        self.assertIn("did not write", self.errors())

    def test_one_failed_review_blocks(self):
        self.approved()
        self.put("approved/q/reviews/skeptic.md", review("cy", "skeptic", "return"))
        self.assertIn("not passed", self.errors())

    def test_publication_needs_editor(self):
        self.approved()
        self.put("publications/q/README.md", "---\ntitle: t\nstatus: public\nsource: approved/q\n"
                 "editor: cy\nrelease_approved_by: cy\ncontributors: [ann]\nversion: 1\n---\n"
                 + "".join(f"## {n}\n\ntext\n\n" for n in snl.PUBLIC_SECTIONS) + SOURCES)
        self.assertIn("editor or maintainer", self.errors())

    # Fix 1: a pull request cannot raise member levels for itself

    def test_pull_request_cannot_raise_levels(self):
        with tempfile.TemporaryDirectory() as base:
            trusted = Path(base) / "contributors.json"
            trusted.write_text(json.dumps({"contributors": PEOPLE}), encoding="utf-8")
            self.put("governance/contributors.json", json.dumps({"contributors": PEOPLE + [
                {"handle": "eve", "level": "domain-reviewer", "topics": ["housing"]}]}))
            self.approved()
            self.put("approved/q/reviews/subject.md", review("eve", "subject"))
            self.assertEqual(self.errors(), "")  # without the base branch's file it would pass
            self.assertIn("eve lacks the level", self.errors(trusted=str(trusted)))
            # A new member can still own work in their first pull request.
            shutil.rmtree(str(self.root / "approved"))
            self.put("library/questions/q/README.md", question(owner="eve"))
            self.assertEqual(self.errors(trusted=str(trusted)), "")

    # Fix 2: every file in the repository is scanned

    def test_files_outside_contributions_are_scanned(self):
        self.put("library/questions/q/README.md", question())
        self.put("scratch/voters.csv", "voter_id,dob\n1,2\n")
        self.put("notes.txt", AWS)
        self.put("library/random/x.md", "x")
        found = self.errors()
        self.assertIn("scratch/voters.csv: possible personal data", found)
        self.assertIn("notes.txt: looks like it contains a key", found)
        self.assertIn("library/random: unknown folder", found)

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_git_ignored_files_are_skipped(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.put(".gitignore", ".env\n")
        self.put(".env", "X=1\n")
        self.put("library/questions/q/README.md", question())
        self.assertEqual(self.errors(), "")
        self.put("notes/voters.csv", "voter_id\n1\n")
        self.assertIn("notes/voters.csv: possible personal data", self.errors())

    # Fix 3: personal data in more shapes

    def test_personal_column_variants_fail(self):
        self.put("library/questions/q/README.md", question())
        cases = {"wa.csv": "StateVoterID,FName,LName,Birthyear\n", "full.csv": "full_name,zip\n",
                 "mail.csv": "Email Address,Phone Number\n", "snake.csv": "email_address,phone_number\n",
                 "titled.csv": "Export 2026\nvoter_id,area\n", "semi.csv": "voter_id;area\n",
                 "tabs.txt": "first name\tarea\n"}
        for name, text in cases.items():
            self.put(f"library/questions/q/{name}", text + "1,2\n")
        found = self.errors()
        for name in cases:
            self.assertIn(f"q/{name}: possible personal data", found)

    def test_aggregate_columns_pass(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/ok.csv",
                 "neighborhood name,site_address,registered_voters,smartphone_share,births\n")
        self.assertEqual(self.errors(), "")

    def test_spreadsheets_and_archives_fail(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/voters.xlsx", b"PK\x03\x04")
        self.put("library/maps/m.zip", b"PK\x03\x04")
        found = self.errors()
        self.assertIn("save the data as CSV", found)
        self.assertIn("archives cannot be checked", found)

    # Fix 4: more kinds of secrets

    def test_more_secrets_fail(self):
        self.put("library/questions/q/README.md", question())
        cases = {"a.txt": "github_pat_" + "A" * 60, "b.txt": "sk_" + "live_" + "A" * 30,
                 "c.txt": "AI" + "za" + "A" * 35, "d.py": "pass" + 'word = "hunter2hunter2"',
                 "e.R": "api_" + 'key <- "abcd1234efgh"'}
        for name, text in cases.items():
            self.put(f"library/questions/q/{name}", text)
        for name in (".env.local", "KEY.PEM", "id_ed25519"):
            self.put(f"library/questions/q/{name}", "x")
        found = self.errors()
        for name in cases:
            self.assertIn(f"q/{name}: looks like it contains a key", found)
        for name in (".env.local", "KEY.PEM", "id_ed25519"):
            self.assertIn(f"q/{name}: secret-style", found)

    def test_safe_secret_lookalikes_pass(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/.env.example", "API_KEY=\n")
        self.put("library/questions/q/run.py", 'api_key = os.environ["API_KEY"]\npassword = "YOUR_PASSWORD"\n')
        self.put("library/questions/q/notes.md", "housing-task-force-recommendations-2026\n")
        self.assertEqual(self.errors(), "")

    # Fix 5: a co-author written without brackets cannot review

    def test_coauthor_without_brackets_cannot_review(self):
        self.approved(extra="contributors: bo\n")
        self.assertIn("subject.md: reviewer must be a registered member who did not write", self.errors())

    # Fix 6: Windows encodings

    def test_the_members_website_never_sends_people_to_github(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "site"
            website.build(snl.DEFAULT_ROOT, out, members=True)
            self.assertFalse(website.MEMBERS, "the public website is the default")
            pages = [p for p in out.rglob("*.html") if "files" not in p.relative_to(out).parts]
            self.assertTrue({"welcome.html", "edit.html", "add.html", "admin.html"} <= {p.name for p in pages})
            for page in pages:
                text = page.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"github\.com/[^/\"]+/[^/\"]+/(issues|edit|blob|commit|tree)|github\.com/signup", text), page.name)
                self.assertIn("member.js", text, page.name)
                self.assertIn('manifest.webmanifest" crossorigin="use-credentials"', text, page.name)
                self.assertRegex(text, r'<a class="adminlink"[^>]* data-admin-only hidden', page.name)
                for target in re.findall(r'href="((?:\.\./)?[a-z]+\.html)', text):
                    self.assertTrue((page.parent / target).resolve().is_file(), f"{page.name} links to {target}")
            kept = (out / "sw.js").read_text(encoding="utf-8")
            self.assertNotIn("index.html", kept, "a private library isn't kept on the device")

    def test_a_private_library_is_never_published_by_the_public_website(self):
        text = (snl.DEFAULT_ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        build, deploy = text.split("jobs:\n")[1].split("\n  deploy:\n")
        self.assertRegex(build, r"(?m)^    if: github\.event\.repository\.private == false$")
        self.assertIn("needs: build", deploy)

    def test_the_assistants_search_list_covers_every_project(self):
        listed = {item["path"]: item for item in website.search_list(snl.DEFAULT_ROOT)}
        self.assertEqual(set(listed), {item["path"] for item in snl.catalog(snl.DEFAULT_ROOT)})
        for item in listed.values():
            self.assertTrue(item["title"] and item["kind"] and item["topic"], item["path"])

    def test_hidden_characters_are_named_and_cannot_break_the_website(self):
        self.put("library/questions/q/n.md", "A first line that is long enough\nsome text \x00 more text\n")
        self.assertIn("n.md: line 2 has a hidden character", "\n".join(snl.check(self.root)))
        self.assertNotIn("\x00", website.inline("a \x007\x00 b `code` c"))

    def test_utf16_files_are_read_and_flagged(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/d.csv", "voter_id,dob\r\n1,2\r\n".encode("utf-16"))
        self.put("library/questions/q/n.txt", AWS.encode("utf-16-le"))
        found = self.errors()
        self.assertIn("d.csv: saved as UTF-16", found)
        self.assertIn("d.csv: possible personal data", found)
        self.assertIn("n.txt: looks like it contains a key", found)

    def test_output_survives_windows_console_encoding(self):
        title = "dᶻidᶻəlal̓ič station"  # a Lushootseed place name
        self.put("library/questions/q/README.md", question().replace("title: t", "title: " + title))
        buffer = io.BytesIO()
        stream = io.TextIOWrapper(buffer, encoding="cp1252")
        old_out, old_root = sys.stdout, snl.DEFAULT_ROOT
        sys.stdout, snl.DEFAULT_ROOT = stream, self.root
        try:
            snl.main(["search", "station"])
            stream.flush()
        finally:
            sys.stdout, snl.DEFAULT_ROOT = old_out, old_root
        self.assertIn(b"station", buffer.getvalue())

    # Fix 7: names and paths that behave the same on Windows, Mac and Linux

    def test_file_fields_need_exact_case_and_forward_slashes(self):
        self.put("library/questions/q/README.md", question(extra="script: clean.py\ncode: [sub\\run.py]\n"))
        self.put("library/questions/q/Clean.py", "x")
        self.put("library/questions/q/sub/run.py", "x")
        found = self.errors()
        self.assertIn("points to 'clean.py'", found)
        self.assertIn("uses backslashes", found)

    def test_unportable_names_fail(self):
        errors = []
        snl.check_names(["library/questions/con/README.md", "a/aux.csv", "a/what?.txt", "a/b./c.md",
                         "Data/x.csv", "data/y.csv", "ok/fine-name.csv"], errors)
        found = "\n".join(errors)
        for name in ("'con'", "'aux.csv'", "'what?.txt'", "'b.'", "data: differs from 'Data'"):
            self.assertIn(name, found)
        self.assertNotIn("fine-name", found)

    # Fix 8: CI tests the proposed checker and uses base-branch levels

    def test_workflow_runs_proposed_tests_with_trusted_levels(self):
        text = (snl.DEFAULT_ROOT / ".github" / "workflows" / "checks.yml").read_text(encoding="utf-8")
        self.assertIn("--trusted-people trusted/governance/contributors.json", text)
        self.assertIn("python -I proposed/tests/test_snl.py", text)

    # Fix 9: careless text

    def test_opened_by_must_be_a_member(self):
        self.put("library/questions/q/README.md", question().replace("| ann |\n", "| Claude |\n"))
        self.assertIn("not 'Claude'", self.errors())

    def test_placeholders_fail(self):
        self.put("library/questions/q/README.md", question().replace("| c | s | p1 |", "| tbd | ... | ? |"))
        self.assertIn("source row 1 needs all 5 columns", self.errors())

    def test_retrieved_must_be_a_real_past_date(self):
        self.put("library/questions/q/README.md", question().replace("2026-12-04", "yesterday"))
        self.assertIn("must be a date written YYYY-MM-DD", self.errors())
        self.put("library/questions/q/README.md", question().replace("2026-12-04", "2999-01-01"))
        self.assertIn("is in the future", self.errors())

    # Review tags: known gaps (TODO) are tagged, not blocked

    def unreviewed(self):
        return question().replace("human_cleaned_by: ann", "human_cleaned_by: TODO") \
            .replace("| ann |\n", "| TODO |\n").replace("## Scope\n\ntext", "## Scope\n\nTODO")

    def test_todo_gaps_are_tagged_not_blocking(self):
        self.put("library/questions/q/README.md", self.unreviewed())
        self.assertEqual(self.errors(), "")
        gaps = []
        snl.check(self.root, gaps=gaps)
        self.assertEqual(sorted({tag for tag, _ in gaps}), ["todo", "unchecked", "unopened"])
        item = snl.catalog(self.root)[0]
        self.assertEqual(item["review"], ["unchecked", "unopened", "todo"])
        self.assertIn("Owner hasn't checked, Sources not opened, Has TODOs |", snl.index_text(self.root))
        lines = snl.report([], gaps)
        self.assertEqual(lines[0], "All checks passed.")
        self.assertIn("library/questions/q: 3 open item(s)", lines)
        self.assertIn("  - source row 1: no member has opened it yet", lines)

    def test_finished_work_is_tagged_checked(self):
        self.put("library/questions/q/README.md", question())
        self.assertEqual(snl.catalog(self.root)[0]["review"], ["checked"])
        self.assertIn("| Checked by owner |", snl.index_text(self.root))

    def test_blanks_and_wrong_sign_offs_still_fail(self):
        self.put("library/questions/q/README.md", question().replace("human_cleaned_by: ann", "human_cleaned_by:"))
        self.assertIn("'human_cleaned_by' is missing or unfinished", self.errors())
        self.put("library/questions/q/README.md", question().replace("human_cleaned_by: ann", "human_cleaned_by: bo"))
        self.assertIn("human_cleaned_by must be the owner", self.errors())
        self.put("library/questions/q/README.md", question().replace("title: t", "title: TODO"))
        self.assertIn("'title' can't be TODO: give it a real value", self.errors())

    def test_approved_work_allows_no_gaps(self):
        self.approved()
        self.put("approved/q/README.md", question(status="approved", extra="datasets: [d]\n")
                 .replace("| ann |\n", "| TODO |\n"))
        self.assertIn("approved/q: source row 1: no member has opened it yet", self.errors())

    def test_promote_needs_every_gap_closed(self):
        self.put("library/questions/q/README.md", self.unreviewed())
        self.put("templates/methodology.md", "m\n")
        self.put("templates/review.md", "r {{role}}\n")
        code, _ = self.cli("promote", str(self.root / "library" / "questions" / "q"))
        self.assertIn("Finish these first", str(code))
        self.assertTrue((self.root / "library" / "questions" / "q").is_dir())

    def test_site_shows_review_tags(self):
        self.put("library/questions/q/README.md", self.unreviewed())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            home = website.build(self.root, out).read_text(encoding="utf-8")
            self.assertIn('<span class="badge review">Owner hasn&#x27;t checked</span>', home)
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            self.assertIn("<strong>Not yet reviewed:</strong> 3 open item(s)", page)
            self.assertNotIn("Fails checks", page)

    # Large data

    def test_size_notes_never_block(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/big.csv", "a\n" + "1\n" * (3 * 1024 * 1024))
        self.assertEqual(self.errors(), "")
        notes = snl.size_notes(self.root)
        self.assertEqual(len(notes), 1)
        self.assertIn("library/questions/q/big.csv: 6 MB", notes[0])
        with mock.patch.object(snl, "REPO_NOTE_BYTES", 1024):
            self.assertIn("Repository: about", snl.size_notes(self.root)[-1])
        code, out = self.cli("check", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("Size notes (these do not block merging):", out)

    def test_raw_folders_stay_off_the_site(self):
        self.put_dataset()
        self.put("library/datasets/d/raw/full.csv", "route,riders\n7,1\n")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            website.build(self.root, out)
            self.assertTrue((out / "files" / "library" / "datasets" / "d" / "riders.csv").is_file())
            self.assertFalse((out / "files" / "library" / "datasets" / "d" / "raw").exists())

    def test_raw_folders_are_ignored_by_git(self):
        rules = (Path(__file__).resolve().parent.parent / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("\nraw/", rules)

    def test_folders_with_only_restored_data_are_skipped(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.put(".gitignore", "raw/\n__pycache__/\n")
        self.put("library/datasets/elsewhere/raw/full.csv", "route,riders\n7,1\n")
        self.put("library/datasets/elsewhere/__pycache__/fetch.pyc", "x")
        self.assertEqual(self.errors(), "")
        # Anything that could be committed makes it a contribution again.
        self.put("library/datasets/elsewhere/riders.csv", "route,riders\n7,1\n")
        self.assertIn("library/datasets/elsewhere: missing README.md", self.errors())
        (self.root / "library/datasets/elsewhere/riders.csv").unlink()
        subprocess.run(["git", "-C", str(self.root), "add", "-f", "library/datasets/elsewhere/raw/full.csv"],
                       check=True)
        self.assertIn("library/datasets/elsewhere: missing README.md", self.errors())

    # Agent setup for new members

    def test_setup_prompt_points_to_a_real_skill(self):
        repo = Path(__file__).resolve().parent.parent
        join = (repo / "JOIN.md").read_text(encoding="utf-8")
        self.assertIn("JOIN.md", (repo / "START-HERE.md").read_text(encoding="utf-8"))
        self.assertIn("START-HERE.md", (repo / "README.md").read_text(encoding="utf-8"))
        for top in (".claude", ".agents"):
            skill = (repo / top / "skills" / "member-setup" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: member-setup", skill)
            self.assertIn("Follow `JOIN.md`", skill)
        self.assertIn(".claude/skills/member-setup/SKILL.md", join)  # the browser route
        steps = re.findall(r"(?m)^## Step (\d) of 7: ", join)
        self.assertEqual(steps, [str(n) for n in range(1, 8)])
        for command in ("doctor", "join", "index", "check"):
            self.assertIn(f"python tools/snl.py {command}", join)

    def test_pdf_fails(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/paper.pdf", b"%PDF-1.7")
        self.assertIn("paper.pdf: PDFs are not stored here", self.errors())

    def test_stale_index_fails(self):
        self.put("library/questions/q/README.md", question())
        self.assertIn("INDEX.md: out of date", self.errors(index=False))
        self.assertEqual(self.errors(index=True), "")


    # Onboarding fixes from the dry run

    def test_branch_named_like_the_slug_does_not_block_new(self):
        self.put(".git/refs/heads/question/permit-timelines", "abc\n")
        self.put("templates/question.md", snl.read(snl.DEFAULT_ROOT / "templates" / "question.md"))
        code, out = self.cli("new", "question", "permit-timelines", "--owner", "ann", "--priority", "housing")
        self.assertIn("Created library/questions/permit-timelines/README.md", out)
        code, out = self.cli("new", "question", "permit-timelines", "--owner", "ann", "--priority", "housing")
        self.assertIn("already exists in library/questions/permit-timelines", str(code))

    def test_new_can_set_the_title(self):
        self.put("templates/question.md", snl.read(snl.DEFAULT_ROOT / "templates" / "question.md"))
        code, out = self.cli("new", "question", "bus-lanes", "--owner", "ann", "--priority", "mobility",
                             "--title", "How much faster are buses in bus lanes?")
        self.assertNotIn("Give it a title first", out)
        meta = snl.parse(self.root / "library" / "questions" / "bus-lanes" / "README.md")[0]
        self.assertEqual(meta["title"], "How much faster are buses in bus lanes?")
        code, out = self.cli("new", "question", "no-title", "--owner", "ann", "--priority", "mobility")
        self.assertIn("Give it a title first", out)

    def test_join_adds_a_member_safely(self):
        self.put("governance/contributors.json", snl.people_json({"_levels": "member | maintainer",
                                                                  "contributors": PEOPLE}))
        self.cli("join", "--handle", "new-member", "--name", "Néw Member")
        added = snl.read_people(self.root / "governance" / "contributors.json")["new-member"]
        self.assertEqual(added, {"handle": "new-member", "name": "Néw Member", "level": "member", "topics": [],
                                 "reviews": []})
        self.assertIn("_levels", json.loads(snl.read(self.root / "governance" / "contributors.json")))
        self.put("library/questions/q/README.md", question(owner="new-member").replace("| ann |", "| new-member |"))
        self.assertEqual(self.errors(), "")
        self.assertIn("already in", str(self.cli("join", "--handle", "New-Member", "--name", "x")[0]))
        self.assertIn("GitHub username", str(self.cli("join", "--handle", "bad name", "--name", "x")[0]))

    def test_public_repository_basics(self):
        repo = Path(__file__).resolve().parent.parent
        license_text = (repo / "LICENSE.md").read_text(encoding="utf-8")
        self.assertIn("CC BY 4.0", license_text)
        self.assertIn("MIT License", license_text)
        people = json.loads((repo / "governance" / "contributors.json").read_text(encoding="utf-8"))
        for person in people["contributors"]:
            self.assertLessEqual(set(person), snl.MEMBER_KEYS)
        skill = (repo / ".claude" / "skills" / "member-setup" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("--discord", skill)
        join = (repo / "JOIN.md").read_text(encoding="utf-8")
        self.assertIn("gh repo fork cwbell33/SNL-PI --clone", join)  # people without an invitation

    # Separate data and claims reviews

    def reviewers(self):
        people = [dict(PEOPLE[0], reviews=[]), dict(PEOPLE[1], reviews=["data"]), dict(PEOPLE[2], reviews=["claims"])]
        self.put("governance/contributors.json", json.dumps({"contributors": people}))

    def finished(self, role, who, verdict="pass", result="pass"):
        rows = "".join(f"| {c} | {result} | |\n" for c in snl.REVIEW_CHECKS[role])
        return (f"---\nreviewer: {who}\nrole: {role}\nverdict: {verdict}\ndate: 2026-12-04\n---\n## Checks\n\n"
                f"| Check | Result | Note |\n| --- | --- | --- |\n{rows}")

    def test_data_and_claims_reviews_are_tagged_separately(self):
        self.reviewers()
        self.put_dataset()
        self.put("library/datasets/d/reviews/data.md", self.finished("data", "bo"))
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/reviews/claims.md", self.finished("claims", "cy", "return", "fail"))
        self.assertEqual(self.errors(), "")
        items = {i["path"]: i for i in snl.catalog(self.root)}
        self.assertEqual(items["library/datasets/d"]["review"], ["checked", "data-reviewed"])
        self.assertEqual(items["library/questions/q"]["review"], ["checked", "claims-returned"])
        self.assertIn("Checked by owner, Data reviewed |", snl.index_text(self.root))
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            page = (out / "pages" / "library--datasets--d.html").read_text(encoding="utf-8")
            self.assertIn("<dt>Data review</dt><dd>Passed: bo, 2026-12-04</dd>", page)
            self.assertNotIn("<dt>Claims review</dt>", page)
            self.assertIn("Checked by its owner; data reviewed by bo.", page)

    def test_review_rules(self):
        self.reviewers()
        self.put_dataset()
        self.put("library/questions/q/README.md", question())
        cases = [("library/datasets/d/reviews/data.md", self.finished("data", "cy"), "not a registered data reviewer"),
                 ("library/datasets/d/reviews/data.md", self.finished("data", "ann"), "not a registered data reviewer"),
                 ("library/datasets/d/reviews/data.md", self.finished("data", "bo", result="fail"),
                  "verdict is pass, but these checks did not pass"),
                 ("library/questions/q/reviews/data.md", self.finished("data", "bo"),
                  "a question has no data review (review the datasets it uses instead)"),
                 ("library/datasets/d/reviews/claims.md", self.finished("claims", "cy"), "a dataset has no claims review")]
        for path, text, expected in cases:
            self.put(path, text)
            self.assertIn(expected, self.errors(), path)
            (self.root / path).unlink()
        people = json.loads(snl.read(self.root / "governance" / "contributors.json"))
        people["contributors"][0]["reviews"] = ["data"]
        self.put("governance/contributors.json", json.dumps(people))
        self.put("library/datasets/d/reviews/data.md", self.finished("data", "ann"))
        self.assertIn("the reviewer must not have written the work", self.errors())
        self.put("library/datasets/d/reviews/data.md", snl.template("data-review", {}))
        self.assertEqual(self.errors(), "")
        gaps = []
        snl.check(self.root, gaps=gaps)
        self.assertIn(("todo", "library/datasets/d/reviews/data.md: the data review is not finished"), gaps)

    def test_promotion_needs_data_reviews(self):
        self.reviewers()
        self.put_dataset()
        self.approved()  # approved/q with passing subject and skeptic reviews
        self.put("approved/q/README.md", question(status="approved", extra="datasets: [library/datasets/d]\n"))
        self.assertIn("the datasets it uses need a passing data review first: library/datasets/d", self.errors())
        self.put("library/datasets/d/reviews/data.md", self.finished("data", "bo"))
        self.assertEqual(self.errors(), "")

    def test_review_command_starts_the_right_file(self):
        self.reviewers()
        self.put_dataset()
        self.put("library/questions/q/README.md", question())
        for name in ("data-review", "claims-review"):
            self.put(f"templates/{name}.md", snl.template(name, {}))  # the real templates
        code, out = self.cli("review", str(self.root / "library" / "datasets" / "d"), "data")
        self.assertIn("Created library/datasets/d/reviews/data.md", out)
        self.assertIn("role: data", snl.read(self.root / "library" / "datasets" / "d" / "reviews" / "data.md"))
        code, _ = self.cli("review", str(self.root / "library" / "questions" / "q"), "data")
        self.assertIn("a question has no data review", str(code))

    def test_code_owners_follow_the_review_split(self):
        self.reviewers()
        self.put("library/questions/q/README.md", question())
        self.put(".github/CODEOWNERS", "/library/datasets/ @bo\n/library/questions/ @cy @org/team\n")
        self.assertEqual(self.errors(), "")
        self.put(".github/CODEOWNERS", "/library/datasets/ @cy  # wrong kind\n")
        self.assertIn(".github/CODEOWNERS: @cy approves /library/datasets/ but is not a data reviewer", self.errors())

    def test_public_records_name_columns_fail(self):
        self.put("library/questions/q/README.md", question())
        for header in ("parcel,Owner Name,value", "parcel,TAXPAYER_NAME", "case,plaintiff,defendant",
                       "permit,applicant_name"):
            self.put("library/questions/q/d.csv", header + "\n1,2,3\n")
            self.assertIn("possible personal data", self.errors(), header)
        self.put("library/questions/q/d.csv", "parcel,owner_occupied,owner_type\n1,yes,llc\n")
        self.assertEqual(self.errors(), "")

    def test_member_entries_hold_only_public_fields(self):
        people = [dict(PEOPLE[0], discord="ann#1", email="ann@example.org")] + PEOPLE[1:]
        self.put("governance/contributors.json", json.dumps({"contributors": people}))
        self.put("library/questions/q/README.md", question())
        self.assertIn("'ann' has discord, email. The repository is public", self.errors())

    def test_people_json_keeps_the_current_layout(self):
        text = (snl.DEFAULT_ROOT / "governance" / "contributors.json").read_text(encoding="utf-8")
        self.assertEqual(snl.people_json(json.loads(text)), text)

    def test_json_typo_is_explained_without_a_cascade(self):
        self.put("governance/contributors.json", '{"contributors": [{"handle": "ann"},]}')
        self.put("library/questions/q/README.md", question())
        found = self.errors()
        self.assertIn("has a typo on line 1", found)
        self.assertNotIn("is not in governance", found)

    def test_doctor_outside_a_git_repository(self):
        advice = dict((a, s) for s, a in snl.doctor(self.root, self.root.parent))
        self.assertIn("FIX", [s for a, s in advice.items() if a.startswith("Run commands from")])
        if shutil.which("git"):
            self.assertTrue(any(a.startswith("This folder is not a Git repository") for a in advice))

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_doctor_flags_missing_identity_and_main(self):
        empty = self.root / "empty-gitconfig"
        empty.write_text("", encoding="utf-8")
        with mock.patch.dict("os.environ", {"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1"}):
            subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
            found = snl.doctor(self.root, self.root)
        text = "\n".join(f"{s} {a}" for s, a in found)
        self.assertIn("FIX Git does not know your name", text)
        self.assertIn("NOTE You are on 'main'", text)
        self.assertIn("NOTE Not connected to GitHub yet", text)
        self.assertIn("OK governance/contributors.json reads correctly", text)

    def test_report_groups_problems_by_folder(self):
        self.put("library/questions/q/README.md", question().replace("title: t", "title: TODO"))
        self.put("library/questions/q/d.csv", "voter_id\n1\n")
        lines = snl.report(snl.check(self.root))
        self.assertEqual(lines[0], "library/questions/q: 2 thing(s) to fix")
        self.assertIn("  - 'title' can't be TODO: give it a real value", lines)
        self.assertTrue(any(line.startswith("  - d.csv: possible personal data") for line in lines))
        self.assertIn("INDEX.md: 1 thing(s) to fix", lines)
        self.assertEqual(snl.report([]), ["All checks passed."])

    def test_queue_hides_unfilled_dates(self):
        self.put("library/questions/q/README.md", question().replace(
            "queue: foundational", "queue: urgent\nnext_date: TODO confirm on the council calendar"))
        code, out = self.cli("queue")
        self.assertIn("urgent       -", out)
        self.assertNotIn("TODO", out)

    def test_templates_offer_an_optional_disclosure(self):
        for name in ("question", "analysis", "publication"):
            self.assertIn("## Disclosure", snl.template(name, {}))
        self.assertNotIn("Disclosure", " ".join(snl.SECTIONS["question"] + snl.PUBLIC_SECTIONS))

    # Browsing: topics, levels, pinning, INDEX.md and the website

    def put_dataset(self, folder="library/datasets/d", title="Riders by route", extra=""):
        self.put(f"{folder}/README.md", dataset(title, extra))
        self.put(f"{folder}/dict.md", "route: route number\n")
        self.put(f"{folder}/clean.py", "print('clean')\n")
        self.put(f"{folder}/riders.csv", "route,riders\n7,1200\n44,900\n")
        self.put(f"{folder}/chart.png", b"\x89PNG\r\n\x1a\n")

    def test_topic_level_and_pinned_are_checked(self):
        self.put("library/questions/q/README.md",
                 question(extra="topic: roads\nlevel: galaxy\npinned: maybe\n"))
        found = self.errors()
        for text in ("topic must be one of", "level must be one of", "pinned must be yes or no"):
            self.assertIn(text, found)
        self.put("library/questions/q/README.md", question(extra="topic: public-safety\nlevel: state\n"))
        self.assertEqual(self.errors(), "")

    def test_topic_defaults_from_priority_and_urgent_questions_pin(self):
        self.put("library/questions/q/README.md", question().replace("priority: housing", "priority: mobility")
                 .replace("queue: foundational", "queue: urgent\nbill: CB 1\ndeciding_body: Council\n"
                                                 "next_date: 2026-12-17"))
        self.put_dataset(extra="topic: other\npinned: yes\n")
        items = {i["path"]: i for i in snl.catalog(self.root)}
        self.assertEqual(items["library/questions/q"]["topic"], "transportation")
        self.assertTrue(items["library/questions/q"]["pinned"])
        self.assertEqual(items["library/datasets/d"]["topic"], "other")
        self.assertTrue(items["library/datasets/d"]["pinned"])

    def test_index_lists_pinned_then_topics_in_order(self):
        self.put("library/questions/q/README.md", question().replace("queue: foundational", "queue: urgent"))
        text = snl.index_text(self.root)
        order = [text.index(h) for h in ("## Pinned", "## Housing (1)", "## Transportation (0)",
                                          "## Public safety & justice (0)", "## Other (0)")]
        self.assertEqual(order, sorted(order))
        self.assertIn("| [t](library/questions/q/) | question | Library |", text)

    def test_site_shows_pinned_work_data_and_charts(self):
        self.put("library/questions/q/README.md", question().replace("queue: foundational", "queue: urgent")
                 .replace("title: t", "title: MHA fee cut"))
        self.put_dataset()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            home = self.library(out)
            self.assertIn("MHA fee cut", home)
            self.assertIn('<span class="badge pin">Pinned</span>', home)
            page = (out / "pages" / "library--datasets--d.html").read_text(encoding="utf-8")
            self.assertIn("<td>1200</td>", page)
            self.assertIn('<img src="../files/library/datasets/d/chart.png"', page)
            self.assertIn("Daily riders by route.", page)
            self.assertTrue((out / "files" / "library" / "datasets" / "d" / "riders.csv").is_file())

    def test_site_marks_drafts_and_escapes_member_text(self):
        self.put_dataset(title="<script>alert(1)</script>")
        self.put("library/questions/q/README.md", question().replace("title: t", "title: TODO"))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            home = self.library(out)
            self.assertNotIn("<script>alert", home)
            self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", home)
            draft = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            self.assertIn("thing(s) to fix before it can merge", draft)
            self.assertIn('badge draft', home)
            self.assertNotIn("Checked by owner", draft)

    def test_markdown_is_safe(self):
        html = website.markdown("<b>x</b> [bad](javascript:alert(1)) [good](https://example.org)\n\n"
                                "| a | b |\n| --- | --- |\n| 1 | 2 |\n\n- one\n- two")
        self.assertNotIn("<b>", html)
        self.assertNotIn('href="javascript', html)
        self.assertIn('<a href="https://example.org">good</a>', html)
        self.assertIn("<th>a</th>", html)
        self.assertIn("<ul><li>one</li><li>two</li></ul>", html)

    def test_library_splits_work_by_kind(self):
        line = "## Bottom line\n\n- **Question:** Why?\n- **Answer so far:** %s\n\n"
        self.put("library/questions/q/README.md", question().replace("## Scope", line % "Yes, a little." + "## Scope"))
        self.put("library/questions/r/README.md", question().replace("## Scope", line % "None yet." + "## Scope"))
        self.put_dataset()
        self.put("library/datasets/d/riders.csv", "year,riders\n2020,5\n2021,7\n")
        self.put("library/maps/m/README.md", question().replace("type: question", "type: map"))
        self.put("library/maps/m/figure.png", "x")
        self.put("library/maps/m/map-region.png", "x")
        self.put("library/visualizations/v/README.md", question().replace("type: question", "type: visualization"))
        self.put("library/visualizations/v/app/index.html", "<!doctype html>")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            page = self.library(out)
            home = (out / "index.html").read_text(encoding="utf-8")
            one = (out / "pages" / "library--datasets--d.html").read_text(encoding="utf-8")
        parts = {key: page.split(f'id="kind-{key}"')[1].split("</section>")[0] for key, *_ in website.KINDS}
        self.assertEqual({key: part.count("<li class=") for key, part in parts.items()},
                         {"question": 2, "analysis": 0, "publication": 0, "map": 1, "visualization": 1, "dataset": 1})
        self.assertIn("Answer so far:</strong> Yes, a little.", parts["question"])
        self.assertIn("No answer yet.</strong> <", parts["question"])
        self.assertIn("2020–2021 · 2 rows", parts["dataset"])
        self.assertIn('src="files/library/maps/m/map-region.png"', parts["map"])
        self.assertIn('href="files/library/visualizations/v/app/index.html">Open it', parts["visualization"])
        self.assertIn('href="library.html#kind-map"', home)
        self.assertNotIn('href="library.html#kind-analysis"', home)  # nothing of that kind yet
        self.assertIn('href="../library.html#kind-dataset">Datasets</a>', one)

    def test_site_shows_notes_files_and_links_within_the_folder(self):
        self.put("library/questions/q/README.md", question().replace(
            "## Scope\n\ntext", "## Scope\n\nSee [the reading list](literature.md) and [data](d.csv). "
            "Not [outside](../../../governance/contributors.json) or [secret](.env)."))
        self.put("library/questions/q/literature.md", "# Reading list\n\n- Paper one, back to [README](README.md)\n")
        self.put("library/questions/q/notes.md", "No heading here.\n")
        self.put("library/questions/q/d.csv", "route,riders\n7,1\n")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            website.build(self.root, out)
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
        self.assertIn('<a href="#doc-literature-md">the reading list</a>', page)
        self.assertIn('<section class="doc prose" id="doc-literature-md"><h2>Reading list</h2>', page)
        self.assertIn('<a href="#main">README</a>', page)
        self.assertIn('<h2>notes.md</h2><p>No heading here.</p>', page)
        self.assertIn('<a href="../files/library/questions/q/d.csv">data</a>', page)
        self.assertNotIn("contributors.json\"", page)
        self.assertNotIn('href=".env"', page)
        self.assertIn("Not outside or secret.", page)

    def test_site_links_between_contributions(self):
        self.put_dataset()
        self.put("library/questions/q/README.md", question().replace(
            "## Scope\n\ntext", "## Scope\n\nUses [the riders data](../../datasets/d/README.md) and "
            "[the folder](../../datasets/d). Not [governance](../../../governance/contributors.json) "
            "or [a missing one](../../datasets/nope/README.md)."))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            website.build(self.root, out)
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
        self.assertIn('<a href="library--datasets--d.html">the riders data</a>', page)
        self.assertIn('<a href="library--datasets--d.html">the folder</a>', page)
        self.assertIn("Not governance or a missing one.", page)

    # Interacting with the site

    def library(self, out):
        """Build the website and return its Library page."""
        website.build(self.root, out)
        return (out / "library.html").read_text(encoding="utf-8")

    def build_site(self, tmp):
        out = Path(tmp) / "site"
        home = website.build(self.root, out).read_text(encoding="utf-8")
        return out, home

    def test_pages_offer_github_forms_and_edits(self):
        self.put("library/questions/q/README.md", self.unreviewed())
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            repo = website.DEFAULT_REPO
            for template in ("comment.yml", "error.yml", "source.yml"):
                self.assertIn(f"{repo}/issues/new?template={template}&amp;", page)
            self.assertIn("page=library%2Fquestions%2Fq", page)
            self.assertIn(f'href="{repo}/edit/main/library/questions/q/README.md"', page)
            self.assertIn("%22library%2Fquestions%2Fq%22", page)  # what others have said
            self.assertIn("template=question.yml", home)
        forms = Path(__file__).resolve().parent.parent / ".github" / "ISSUE_TEMPLATE"
        for template in ("comment.yml", "error.yml", "source.yml"):
            self.assertIn("id: page", (forms / template).read_text(encoding="utf-8"))
        self.assertTrue((forms / "question.yml").is_file())

    def test_repo_url_comes_from_the_github_remote(self):
        with mock.patch.object(snl, "git", return_value="git@github.com:someone/other-repo.git"):
            self.assertEqual(website.repo_url(self.root), "https://github.com/someone/other-repo")
        with mock.patch.object(snl, "git", return_value=None):
            self.assertEqual(website.repo_url(self.root), website.DEFAULT_REPO)

    def test_citation_says_how_far_it_was_reviewed(self):
        self.put("library/questions/q/README.md", self.unreviewed())
        self.put("library/questions/done/README.md", question().replace("title: t", "title: Done"))
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            draft = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            done = (out / "pages" / "library--questions--done.html").read_text(encoding="utf-8")
            self.assertIn("Internal draft, not yet checked by its owner; claims not yet reviewed.", draft)
            self.assertIn("Checked by its owner; claims not yet reviewed.", done)
            self.assertIn('data-path="library/questions/q"', draft)
            self.assertIn("data-save", draft)
            self.assertIn('<script src="../app.js"></script>', draft)

    def test_assistant_requests_fit_the_page(self):
        self.put("library/questions/q/README.md", self.unreviewed())
        self.put_dataset()
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            question_page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            data_page = (out / "pages" / "library--datasets--d.html").read_text(encoding="utf-8")
            self.assertIn("Fact-check its sources", question_page)
            self.assertIn("Go through what&#x27;s unreviewed", question_page)
            self.assertIn("look at library/questions/q.", question_page)
            self.assertIn("Check the data is current", data_page)
            self.assertIn("Ask me before running it", data_page)
            self.assertNotIn("Go through what", data_page)

    def test_table_data_is_embedded_safely(self):
        self.put_dataset()
        self.put("library/datasets/d/riders.csv", 'route,note\n7,"</script><script>alert(1)</script>"\n')
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            page = (out / "pages" / "library--datasets--d.html").read_text(encoding="utf-8")
            self.assertIn('<div class="datatable" data-source="data-0">', page)
            data = page.split('<script type="application/json" id="data-0">')[1].split("</script>")[0]
            self.assertNotIn("<", data)
            self.assertEqual(json.loads(data)["rows"], [["7", "</script><script>alert(1)</script>"]])
            self.assertEqual(json.loads(data)["total"], 1)

    # More of the website: calendar, bottom line, to do, data catalog, handout, definitions, history

    def dated_question(self, folder, when, title="Bus lanes, citywide"):
        self.put(f"library/questions/{folder}/README.md", question().replace("title: t", f"title: {title}")
                 .replace("queue: foundational", f"queue: urgent\nbill: CB 1\ndeciding_body: Council; Transportation\n"
                                                 f"next_date: {when.isoformat()}"))

    def test_coming_up_and_calendar_files(self):
        from datetime import date, timedelta
        soon, past = date.today() + timedelta(days=10), date.today() - timedelta(days=3)
        self.dated_question("soon", soon)
        self.dated_question("past", past, "Old vote")
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            section = home.split('id="coming-up"')[1].split("</section>")[0]
            self.assertIn("Bus lanes, citywide", section)
            self.assertNotIn("Old vote", section)
            self.assertIn(f'data-date="{soon.isoformat()}"', section)
            self.assertIn('href="calendar/library--questions--soon.ics" download', section)
            ics = (out / "calendar" / "library--questions--soon.ics").read_bytes().decode("utf-8")
            self.assertIn(f"DTSTART;VALUE=DATE:{soon:%Y%m%d}\r\n", ics)
            self.assertIn("SUMMARY:CB 1: Bus lanes\\, citywide", ics)
            self.assertIn("Decided by Council\\; Transportation", ics)
            self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in ics.split("\r\n")))
            self.assertIn("Bus lanes", (out / "calendar.ics").read_text(encoding="utf-8"))
            self.assertNotIn("Old vote", (out / "calendar.ics").read_text(encoding="utf-8"))

    def test_bottom_line_box(self):
        line = ("## Bottom line\n\n- **Question:** Do bus lanes speed buses?\n- **Answer so far:** Yes, by about "
                "a tenth.\n- **How sure we are:** Medium.\n- **Still open:** Weekends.\n\n")
        self.put("library/questions/q/README.md", question().replace("---\n## Scope", "---\n" + line + "## Scope"))
        self.put("library/questions/r/README.md", question().replace("title: t", "title: r"))
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            box = page.split('<section class="bottomline"')[1].split("</section>")[0]
            self.assertIn("Yes, by about a tenth.", box)
            self.assertIn("How far it has been checked:</strong> Checked by its owner; claims not yet reviewed.", box)
            article = page.split('<article class="prose">')[1].split("</article>")[0]
            self.assertNotIn("Bottom line", article)
            items = {i["path"]: i for i in website.enrich(self.root, snl.catalog(self.root), [])}
            self.assertEqual(items["library/questions/q"]["summary"], "Yes, by about a tenth.")  # cards show it
            empty = (out / "pages" / "library--questions--r.html").read_text(encoding="utf-8")
            self.assertIn("not written yet", empty)

    def test_todo_page_lists_who_can_do_what(self):
        self.reviewers()
        self.put_dataset()
        self.put("library/questions/q/README.md", self.unreviewed())
        self.put("library/questions/q/reviews/claims.md", self.finished("claims", "cy", "return", "fail"))
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            todo = (out / "todo.html").read_text(encoding="utf-8")
            owner = todo.split("Waiting on the owner")[1].split("</section>")[0]
            self.assertIn('data-who="ann"', owner)  # the owner's sign-offs
            self.assertIn("sign off as read and cleaned; 1 other TODO", owner)
            self.assertNotIn("to open", owner)
            opening = todo.split("Sources anyone can open")[1].split("</section>")[0]
            self.assertIn("1 source to open", opening)
            self.assertIn('data-who="ann bo cy"', opening)  # "Opened by" is whoever opened it
            self.assertLess(todo.index("Sources anyone can open"), todo.index("Waiting on the owner"))
            data = todo.split("Waiting for a data review")[1].split("</section>")[0]
            self.assertIn('data-who="bo"', data)  # the data reviewer, not the owner
            self.assertIn("python tools/snl.py review library/datasets/d data", data)
            returned = todo.split("Changes asked by a reviewer")[1]
            self.assertIn("cy asked for changes in the claims review", returned)
            self.assertIn('<option value="bo">bo</option>', todo)

    def test_data_catalog_page(self):
        self.put_dataset()
        self.put("library/datasets/d/riders.csv", "year,riders\n2020,5\n2021,7\n")
        self.put("library/questions/q/README.md", question().replace(
            "## Scope\n\ntext", "## Scope\n\nUses [riders](../../datasets/d/README.md)."))
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            page = (out / "data.html").read_text(encoding="utf-8")
            row = page.split('<tr class="item"')[1].split("</tr>")[0]
            self.assertIn("<td>2020–2021</td>", row)
            self.assertIn("<td>CC0</td>", row)
            self.assertIn('<td class="num">2</td>', row)
            self.assertIn('href="pages/library--questions--q.html"', row)  # used by

    def test_print_handout(self):
        self.put("library/questions/q/README.md", question(extra="bill: CB 7\n"))
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
            sheet = page.split('<section class="handout">')[1]
            self.assertIn("<dt>Bill or ordinance</dt><dd>CB 7</dd>", sheet)
            self.assertIn("<h2>Sources</h2>", sheet)
            self.assertIn("Cite as:", sheet)
            self.assertIn("data-print", page)
            self.assertIn("body.print-handout main > :not(.handout)", (out / "style.css").read_text(encoding="utf-8"))

    def test_definitions_mark_first_use_outside_links_and_code(self):
        glossary = {"MHA": "A fee & rule.", "elasticity": "Percent per percent."}
        html = ("<h2>MHA</h2><p>The <a href='x'>MHA page</a> and <code>MHA</code>, then MHA again and MHA once "
                "more. Elasticity matters.</p>")
        used = set()
        result = website.define(html, glossary, used)
        self.assertEqual(result.count('class="term"'), 2)
        self.assertIn("<h2>MHA</h2>", result)
        self.assertIn("<a href='x'>MHA page</a>", result)
        self.assertIn('title="A fee &amp; rule."', result)
        self.assertIn(">Elasticity</abbr>", result)
        self.assertEqual(used, {"MHA", "elasticity"})
        self.put("glossary.md", "| Term | Meaning |\n| --- | --- |\n| MHA | A fee. |\n")
        self.assertEqual(website.load_glossary(self.root), {"MHA": "A fee."})

    def test_full_text_search_and_history_page(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/notes.md", "# Notes\n\nThe zebra crossing study.\n")
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            self.assertIn("zebra crossing", (out / "library.html").read_text(encoding="utf-8"))  # searchable, from a notes file
            self.assertIn("No history available", (out / "changes.html").read_text(encoding="utf-8"))
        log = ("\x1e2026-12-05\x1fabc1234\x1fCorrect: rent figure\n\nlibrary/questions/q/README.md\n"
               "\x1e2026-12-04\x1fdef5678\x1fAdd a note\n\nlibrary/questions/q/notes.md\n")
        items = website.enrich(self.root, snl.catalog(self.root), [])
        with mock.patch.object(snl, "git", return_value=log):
            page = website.changes_page(self.root, items, website.DEFAULT_REPO)
        self.assertIn('Correct: rent figure <span class="badge draft">Correction</span>', page)
        self.assertIn(f'{website.DEFAULT_REPO}/commit/def5678', page)
        self.assertEqual(page.count('href="pages/library--questions--q.html"'), 2)

    def test_site_will_not_overwrite_another_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "notes.txt").write_text("keep me", encoding="utf-8")
            with self.assertRaises(SystemExit):
                website.build(self.root, Path(tmp))
            self.assertTrue((Path(tmp) / "notes.txt").is_file())

    # Claims ledger: any member checks claims; a claims review passes on key claims plus a sample

    def ledger(self, rows, folder="library/questions/q"):
        header = ("| ID | Claim | Where | Source | Page, table or field | Must check | Assistant pre-check | "
                  "Checked by | Result | Note | Date |\n" + "| --- " * 11 + "|\n")
        lines = "".join("| " + " | ".join(r) + " |\n" for r in rows)
        self.put(f"{folder}/reviews/claims-ledger.md", "# Claims ledger\n\n## Claims\n\n" + header + lines)

    def row(self, n, must="", who="TODO", result="TODO", day="TODO", pre=""):
        return [f"C{n}", f"claim {n}", "README.md", "s", "p1", must, pre, who, result, "", day]

    def test_ledger_records_checks_by_registered_members(self):
        self.put("library/questions/q/README.md", question())
        self.ledger([self.row(1, "key", "bo", "supported", "2026-12-07"), self.row(2)])
        self.assertEqual(self.errors(), "")
        item = next(i for i in snl.catalog(self.root) if i["path"] == "library/questions/q")
        self.assertEqual(item["claims"], {"claims": 2, "checked": 1, "must": 1, "must_checked": 1,
                                          "must_supported": 1, "key": 1, "sample": 0})
        self.assertNotIn("unverified", item["review"])

    def test_ledger_refuses_checks_without_a_person_result_or_date(self):
        self.put("library/questions/q/README.md", question())
        self.ledger([self.row(1, who="TODO", result="supported", day="2026-12-07"),
                     self.row(2, who="stranger", result="supported", day="2026-12-07"),
                     self.row(3, who="bo", result="maybe", day="2026-12-07"),
                     self.row(4, who="bo", result="TODO", day="TODO"),
                     self.row(5, "important")])
        errors = self.errors()
        self.assertIn("claim C1: 'Checked by' must be the handle of the registered member", errors)
        self.assertIn("claim C2: 'Checked by' must be the handle", errors)
        self.assertIn("claim C3: result must be one of supported, partly, unsupported, unreachable", errors)
        self.assertIn("claim C4: has 'Checked by' or 'Date' but no result", errors)
        self.assertIn("claim C5: 'Must check' is key, sample or left empty", errors)

    def test_unchecked_key_claims_and_bad_findings_are_tagged_not_blocked(self):
        self.put("library/questions/q/README.md", question())
        self.ledger([self.row(1, "key"), self.row(2, who="ann", result="unsupported", day="2026-12-07")])
        self.assertEqual(self.errors(), "")
        item = next(i for i in snl.catalog(self.root) if i["path"] == "library/questions/q")
        self.assertIn("unverified", item["review"])
        self.assertTrue(any("1 of 1 must-check claim(s) not checked yet" in g for g in item["gaps"]))
        self.assertTrue(any("C2 was found unsupported: fix the text or the source" in g for g in item["gaps"]))

    def test_claims_review_passes_only_when_key_and_sampled_claims_are_supported(self):
        self.reviewers()
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/reviews/claims.md", self.finished("claims", "cy"))
        self.assertIn("there is no reviews/claims-ledger.md", self.errors())
        self.ledger([self.row(1, "key", "bo", "supported", "2026-12-07"), self.row(2)])
        self.assertIn("the random sample hasn't been drawn", self.errors())
        self.ledger([self.row(1, "key", "bo", "supported", "2026-12-07"), self.row(2, "sample")])
        self.assertIn("1 must-check claim(s) are not checked and supported", self.errors())
        self.ledger([self.row(1, "key", "bo", "supported", "2026-12-07"),
                     self.row(2, "sample", "ann", "supported", "2026-12-07")])
        self.assertEqual(self.errors(), "")
        item = next(i for i in snl.catalog(self.root) if i["path"] == "library/questions/q")
        self.assertIn("claims-reviewed", item["review"])

    def test_claims_command_builds_the_ledger_and_keeps_checks(self):
        self.put("templates/claims-ledger.md", snl.read(snl.DEFAULT_ROOT / "templates" / "claims-ledger.md"))
        sources = ("| A | Paper, https://example.org/a | p. 3 | 2026-12-01 | TODO |\n"
                   "| B | Same paper | p. 9 | 2026-12-01 | TODO |\n")
        self.put("library/questions/q/README.md", question() + sources)
        code, out = self.cli("claims", str(self.root / "library/questions/q"))
        self.assertIn("added 3 claim(s)", out)
        path = self.root / "library/questions/q/reviews/claims-ledger.md"
        _, rows = snl.ledger_table(path)
        self.assertEqual([r["id"] for r in rows], ["C1", "C2", "C3"])
        self.assertEqual(rows[2]["source"], "Paper, https://example.org/a")
        self.assertEqual(rows[2]["where"], "README.md, Sources row 3")
        text = path.read_text(encoding="utf-8").replace("| C1 | c | README.md, Sources row 1 | s | p1 |  |  | TODO "
                                                        "| TODO |  | TODO |",
                                                        "| C1 | c | README.md, Sources row 1 | s | p1 | key |  | bo "
                                                        "| supported |  | 2026-12-07 |")
        self.assertIn("| key |  | bo | supported |", text)
        self.put("library/questions/q/reviews/claims-ledger.md", text)
        self.put("library/questions/q/README.md", question() + sources + "| D | s | p | 2026-12-01 | TODO |\n")
        code, out = self.cli("claims", str(self.root / "library/questions/q"), "--sample")
        self.assertIn("added 1 claim(s)", out)
        self.assertIn("drew 3 for the sample", out)
        _, rows = snl.ledger_table(path)
        self.assertEqual(rows[0]["checked by"], "bo")
        self.assertEqual([r["must check"] for r in rows], ["key", "sample", "sample", "sample"])
        self.assertIn("Drawn at random on", path.read_text(encoding="utf-8"))
        self.assertNotIn("No sample drawn yet", path.read_text(encoding="utf-8"))
        code, out = self.cli("claims", str(self.root / "library/questions/q"), "--sample")
        self.assertIn("drew 0 for the sample", out)
        self.assertEqual(self.errors(), "")

    def test_sample_size_is_a_fifth_and_at_least_five(self):
        self.assertEqual([snl.sample_size(n) for n in (0, 3, 5, 10, 25, 40)], [0, 3, 5, 5, 5, 8])

    def test_datasets_have_no_claims_ledger(self):
        self.put_dataset()
        self.ledger([self.row(1)], folder="library/datasets/d")
        self.assertIn("a dataset has no claims review, so no claims ledger", self.errors())

    def test_todo_page_lists_claims_any_member_can_check(self):
        self.put("library/questions/q/README.md", question())
        self.ledger([self.row(1, "key"), self.row(2)])
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            todo = (out / "todo.html").read_text(encoding="utf-8")
            page = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
        self.assertIn("Claims anyone can check", todo)
        self.assertIn("2 claims to check, 1 of them must-check", todo)
        self.assertIn('data-who="ann bo cy"', todo)
        self.assertIn("0 of 2 claims checked against their sources (0 of 1 must-check)", page)

    # The "Check a claim" form: anyone can send it, a maintainer merges it

    def form(self, **change):
        values = {"project": "library/questions/q", "claim": "C1", "claim_text": "claim 1",
                  "result": "supported: the source says it", "found": "Page 3, table 2.", "name": "Dee Example",
                  "confirm": "- [X] I opened the source myself.\n- [x] It will be public."}
        values.update(change)
        return "\n\n".join(f"### {claim_form.FIELDS[k]}\n\n{v or '_No response_'}" for k, v in values.items())

    def form_project(self):
        self.put("library/questions/q/README.md", question())
        self.ledger([self.row(1, "key"), self.row(2, "", "bo", "supported", "2026-12-07")])
        self.put("INDEX.md", snl.index_text(self.root))

    def send(self, login="dee", **change):
        return claim_form.record(self.root, login, claim_form.parse_form(self.form(**change)))

    def test_form_records_the_check_and_adds_a_new_member(self):
        self.form_project()
        done = self.send()
        self.assertEqual((done["claim"], done["result"], done["handle"], done["joined"]),
                         ("C1", "supported", "dee", True))
        _, rows = snl.ledger_table(self.root / "library/questions/q/reviews/claims-ledger.md")
        self.assertEqual((rows[0]["checked by"], rows[0]["result"], rows[0]["note"]),
                         ("dee", "supported", "Page 3, table 2."))
        self.assertEqual(snl.read_people_safely(self.root)["dee"]["name"], "Dee Example")
        self.assertEqual(self.errors(index=False), "")

    def test_form_text_cannot_break_the_table_add_markup_or_mention_people(self):
        self.form_project()
        self.send(found="ok |\n| C2 | x | <img src=y> [link](http://e.example) @cwbell33 `code`", name="<b>")
        _, rows = snl.ledger_table(self.root / "library/questions/q/reviews/claims-ledger.md")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["_cells"], len(snl.LEDGER_COLUMNS))
        for bad in ("|", "<", ">", "[", "]", "@", "`"):
            self.assertNotIn(bad, rows[0]["note"])
        self.assertEqual(rows[1]["claim"], "claim 2")
        self.assertEqual(snl.read_people_safely(self.root)["dee"]["name"], "dee")

    def test_form_is_refused_with_a_plain_reason(self):
        self.form_project()
        cases = [({"confirm": "- [X] one\n- [ ] two"}, "both boxes"),
                 ({"project": "../../.github"}, "no claims ledger"),
                 ({"claim": "C9"}, "isn't in that project's ledger"),
                 ({"claim": "C1; rm -rf"}, "should look like C12"),
                 ({"claim_text": "something else"}, "has changed since"),
                 ({"result": "maybe"}, "choose what you found"),
                 ({"found": ""}, "say where you found it"),
                 ({"found": "write me at someone@example.org"}, "email address or phone number"),
                 ({"found": "word " * 80}, "keep")]
        for change, reason in cases:
            with self.subTest(reason):
                with self.assertRaises(claim_form.Refused) as refused:
                    self.send(**change)
                self.assertIn(reason, str(refused.exception))
                self.assertNotIn("example.org", str(refused.exception))
        with self.assertRaises(claim_form.Refused):
            self.send("not a username")
        self.assertNotIn("dee", snl.read_people_safely(self.root))

    def test_form_fields_match_the_issue_template(self):
        repo = Path(__file__).resolve().parent.parent
        template = (repo / ".github/ISSUE_TEMPLATE/claim-check.yml").read_text(encoding="utf-8")
        for key, label in claim_form.FIELDS.items():
            self.assertIn(f"id: {key}\n", template.replace("\r\n", "\n"))
            self.assertIn(f"label: {label}\n", template.replace("\r\n", "\n"))
        for result in snl.LEDGER_RESULTS:
            self.assertIn(f'- "{result}: ', template)
        workflow = (repo / ".github/workflows/claim-check.yml").read_text(encoding="utf-8")
        self.assertNotIn("github.event.issue.body", workflow)
        self.assertNotIn("${{ github.event.issue.title", workflow)

    def test_saved_checks_collect_on_one_branch_and_survive_a_race(self):
        self.form_project()
        with tempfile.TemporaryDirectory() as tmp:
            origin, work = Path(tmp) / "origin.git", Path(tmp) / "work"

            def git(*args, cwd=self.root):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org",
                                "-c", "core.autocrlf=false", *args], cwd=str(cwd), check=True, capture_output=True)

            self.ledger([self.row(1, "key"), self.row(2, "sample")])
            self.put("INDEX.md", snl.index_text(self.root))
            git("init", "-q", "-b", "main")
            git("add", "-A")
            git("commit", "-q", "-m", "start")
            git("clone", "-q", "--bare", str(self.root), str(origin), cwd=tmp)
            git("clone", "-q", str(origin), str(work), cwd=tmp)
            git("config", "core.autocrlf", "false", cwd=work)

            claim_form.save(work, "dee", claim_form.parse_form(self.form()), 5)
            real, pushes = claim_form.run, []

            def lose_the_first_push(root, *args):
                if args[0] == "push" and not pushes:
                    pushes.append(1)
                    return subprocess.CompletedProcess(args, 1, "", "rejected")
                return real(root, *args)

            with mock.patch.object(claim_form, "run", lose_the_first_push):
                claim_form.save(work, "eve", claim_form.parse_form(self.form(claim="C2", claim_text="claim 2")), 6)
            show = lambda *a: subprocess.run(["git", *a], cwd=str(origin), capture_output=True, text=True,
                                             check=True).stdout
            ledger = show("show", "claim-checks:library/questions/q/reviews/claims-ledger.md")
            self.assertIn("| dee | supported |", ledger)
            self.assertIn("| eve | supported |", ledger)
            log = show("log", "--format=%B", "main..claim-checks")
            self.assertIn("Closes #5", log)
            self.assertIn("Closes #6", log)
            self.assertNotIn("dee", show("show", "main:library/questions/q/reviews/claims-ledger.md"))

    def test_check_claims_page_offers_unchecked_claims_with_a_filled_in_form(self):
        self.put("library/questions/q/README.md", question())
        rows = [self.row(1), self.row(2, "", "bo", "supported", "2026-12-07"), self.row(3, "key")]
        rows[2][3] = "Paper, https://example.org/a_(b)."
        self.ledger(rows)
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "check.html").read_text(encoding="utf-8")
            project = (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8")
        self.assertIn('href="check.html"', home)
        self.assertEqual(page.count("data-claim>"), 2)
        self.assertLess(page.index("claim C3"), page.index("claim C1"))
        self.assertIn("template=claim-check.yml", page)
        self.assertIn("claim=C3", page)
        self.assertIn("project=library%2Fquestions%2Fq", page)
        self.assertIn('href="https://example.org/a_(b)"', page)
        self.assertIn("No link is recorded", page)
        self.assertIn('href="../check.html">Check a claim</a>', project)

    # The app: a home page with one thing to do, answers written in the page, and offline reading

    def test_home_opens_with_a_plain_claim_and_links_to_it(self):
        self.put("library/questions/q/README.md", question())
        self.put("glossary.md", "| Term | Meaning |\n| --- | --- |\n| elasticity | How much one thing moves another. |\n")
        rows = [self.row(1, "key"), self.row(2), self.row(3)]
        rows[0][1], rows[0][3] = "The elasticity is 0.3", "Paper, https://example.org/a"
        rows[2][1], rows[2][3] = "The city has 408,579 homes", "Census, https://example.org/b"
        self.ledger(rows)
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "check.html").read_text(encoding="utf-8")
        order = [home.index(f'data-pick="q-C{n}"') for n in (3, 1, 2)]  # plain with a link, jargon, no link
        self.assertEqual(order, sorted(order))
        self.assertIn('href="check.html#q-C3"', home)
        self.assertIn('id="q-C3"', page)
        self.assertIn("0 of 3 claims checked", home)
        self.assertIn(">elasticity</abbr>", page)

    def test_home_without_claims_points_to_other_ways_to_help(self):
        self.put("library/questions/q/README.md", question())
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "check.html").read_text(encoding="utf-8")
        self.assertNotIn("data-pick", home)
        self.assertIn('href="join.html#ways"', home)
        self.assertNotIn('id="checkform"', page)

    def test_answers_written_in_the_page_match_the_github_form(self):
        form = (REPO / ".github" / "ISSUE_TEMPLATE" / "claim-check.yml").read_text(encoding="utf-8")
        for value, _, _ in website.CHECK_RESULTS:
            self.assertIn(f'- "{value}"', form)
        self.assertEqual([v.split(":")[0] for v, _, _ in website.CHECK_RESULTS], list(snl.LEDGER_RESULTS))
        for text in website.CHECK_CONFIRM:
            self.assertIn(f"- label: {text}", form)
        self.assertEqual(website.CHECK_CONFIRM.count(website.CHECK_TRIED), 0)
        page = website.check_form(website.DEFAULT_REPO)
        self.assertIn(website.esc(json.dumps(claim_form.FIELDS)), page)
        self.assertNotIn("checked>", page)  # a person ticks these, never the page
        # The workflow records an issue by its title, so one opened without the form's label still counts.
        workflow = (REPO / ".github" / "workflows" / "claim-check.yml").read_text(encoding="utf-8")
        self.assertIn("startsWith(github.event.issue.title, '[Claim check]')", workflow)
        self.assertIn("'[Claim check] ' +", website.SCRIPT)

    def test_the_site_can_be_kept_on_a_phone(self):
        self.put("library/questions/q/README.md", question())
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            manifest = json.loads((out / "manifest.webmanifest").read_text(encoding="utf-8"))
            for icon in manifest["icons"]:
                self.assertTrue((out / icon["src"]).is_file(), icon["src"])
            worker = (out / "sw.js").read_text(encoding="utf-8")
            self.assertNotIn("__", worker)
            for name in website.SHELL:
                self.assertTrue((out / name).is_file(), name)
            for href, _, _ in website.TABS:
                self.assertIn(f'<a href="{href}"', home)
                self.assertTrue((out / href).is_file(), href)
            self.assertIn('rel="manifest" href="../manifest.webmanifest"',
                          (out / "pages" / "library--questions--q.html").read_text(encoding="utf-8"))
            self.put("library/questions/q/README.md", question().replace("title: t", "title: Another title")
                     .replace("queue: foundational", "queue: urgent"))
            website.build(self.root, out)
            self.assertNotEqual((out / "sw.js").read_text(encoding="utf-8"), worker)  # new pages, new copy

    # Two people checking the same claim: nobody is turned away

    def ledger_state(self):
        path = self.root / "library/questions/q/reviews/claims-ledger.md"
        row = snl.ledger_table(path)[1][0]
        return ((row["checked by"], row["result"]),
                [(o["checked by"], o["result"]) for o in snl.other_checks(path)])

    def test_second_check_is_kept_and_a_problem_outranks_supported(self):
        self.form_project()
        self.assertFalse(self.send("dee")["second"])
        done = self.send("eve")
        self.assertEqual((done["second"], done["earlier"]), (True, "supported"))
        self.assertEqual(self.ledger_state(), (("dee", "supported"), [("eve", "supported")]))
        self.send("fay", result="partly: only some of it holds", found="The year differs.")
        self.assertEqual(self.ledger_state(),
                         (("fay", "partly"), [("eve", "supported"), ("dee", "supported")]))
        self.send("gil")
        self.assertEqual(self.ledger_state()[0], ("fay", "partly"))  # a later form can't clear a problem
        self.assertIn(("gil", "supported"), self.ledger_state()[1])
        self.assertEqual(self.errors(index=False), "")

    def test_anything_outranks_could_not_open_and_people_can_correct_themselves(self):
        self.form_project()
        self.send("dee", result="unreachable: I couldn't open the source", found="Link is dead.")
        self.send("eve")
        self.assertEqual(self.ledger_state(), (("eve", "supported"), [("dee", "unreachable")]))
        self.send("eve", result="unsupported: the source doesn't say it", found="Misread it first.")
        self.send("eve")
        self.assertEqual(self.ledger_state(), (("eve", "supported"), [("dee", "unreachable")]))
        self.send("dee")
        self.send("dee")
        self.assertEqual(self.ledger_state(), (("eve", "supported"), [("dee", "supported")]))

    def test_other_checks_are_validated_and_survive_drawing_the_sample(self):
        self.form_project()
        self.send("dee")
        self.send("eve")
        self.put("templates/claims-ledger.md", snl.read(snl.DEFAULT_ROOT / "templates" / "claims-ledger.md"))
        path = self.root / "library/questions/q/reviews/claims-ledger.md"
        self.cli("claims", str(self.root / "library/questions/q"), "--sample")
        self.assertEqual([o["checked by"] for o in snl.other_checks(path)], ["eve"])
        body = path.read_text(encoding="utf-8")
        self.assertLess(body.index("## Other checks"), body.index("## Sample"))
        self.assertLess(body.index("## Sample"), body.index("Drawn at random"))
        self.put("library/questions/q/reviews/claims-ledger.md",
                 body.replace("| C1 | eve | supported |", "| C9 | eve | supported |"))
        self.assertIn("other check of C9: needs a claim number from the table above", self.errors())
        self.put("library/questions/q/reviews/claims-ledger.md",
                 body.replace("| C1 | eve | supported |", "| C1 | stranger | maybe |"))
        errors = self.errors()
        self.assertIn("other check of C1: result must be one of", errors)
        self.assertIn("other check of C1: 'Checked by' must be the handle", errors)

    def test_check_page_leaves_problems_to_the_owner_and_groups_for_shuffling(self):
        self.put("library/questions/q/README.md", question())
        self.ledger([self.row(1, "key"), self.row(2, "", "bo", "partly", "2026-12-07"),
                     self.row(3, "", "bo", "unreachable", "2026-12-07")])
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = self.build_site(tmp)
            page = (out / "check.html").read_text(encoding="utf-8")
            script = (out / "app.js").read_text(encoding="utf-8")
        self.assertEqual(page.count("data-claim>"), 2)
        self.assertNotIn("claim C2", page)
        self.assertIn("1 found a problem and wait for the owner to fix.", page)
        self.assertIn("couldn&#x27;t open this source", page)
        self.assertIn('data-tier="010" data-claim', page)
        self.assertIn("getAttribute('data-tier')", script)

    # Skills and guides must not drift from the tool

    def test_every_command_in_the_skills_and_guides_exists(self):
        repo = Path(__file__).resolve().parent.parent
        files = sorted(repo.glob(".claude/skills/*/SKILL.md")) + [repo / n for n in
                 ("AGENTS.md", "README.md", "START-HERE.md", "JOIN.md", "CONTRIBUTING.md")]
        helps, seen = {}, 0
        for path in files:
            text = path.read_text(encoding="utf-8")
            for command, rest in re.findall(r"python tools/snl\.py ([a-z][a-z-]*)([^`\n]*)", text):
                with self.subTest(f"{path.name}: {command}"):
                    if command not in helps:
                        helps[command] = self.cli(command, "--help")
                    code, help_text = helps[command]
                    self.assertEqual(code, 0, f"{path}: no such command '{command}'")
                    for flag in re.findall(r"(?<!\S)(--[a-z][a-z-]*)", rest):
                        self.assertIn(flag, help_text, f"{path}: '{command}' has no {flag}")
                    seen += 1
        self.assertGreater(seen, 20)

    def test_skills_are_named_described_and_ask_for_no_contact_details(self):
        repo = Path(__file__).resolve().parent.parent
        skills = sorted(repo.glob(".claude/skills/*/SKILL.md"))
        self.assertGreaterEqual(len(skills), 11)
        for path in skills:
            with self.subTest(path.parent.name):
                text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
                meta = snl.parse(path)[0]
                self.assertEqual(meta.get("name"), path.parent.name)
                self.assertGreater(len(meta.get("description", "")), 20)
                self.assertNotRegex(text, r"(?i)(discord|email|phone)[^.\n]{0,40}they give")

    def test_skills_page_is_built_from_every_skill(self):
        repo = Path(__file__).resolve().parent.parent
        names = sorted(p.parent.name for p in repo.glob(".claude/skills/*/SKILL.md"))
        self.assertEqual(sorted(website.read_skills(repo)), names)  # every skill has both plain-words lines
        self.put(".claude/skills/make-tea/SKILL.md",
                 '---\nname: make-tea\ndescription: Use when tea is wanted by anyone.\n---\n\n'
                 '**Members say:** "Make <tea>."\n**What it does:** Boils water.\n')
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "skills.html").read_text(encoding="utf-8")
        self.assertIn('href="skills.html"', home)
        self.assertIn("<h2>Other</h2>", page)
        self.assertIn('data-copy="Make &lt;tea&gt;."', page)
        self.assertIn("Boils water.", page)
        self.assertIn("/blob/main/.claude/skills/make-tea/SKILL.md", page)

    # Get involved: ways to help, member profiles, the join form and the local website

    def ways_file(self):
        self.put(snl.WAYS_FILE, (REPO / snl.WAYS_FILE).read_text(encoding="utf-8"))

    def test_ways_to_help_parse_and_match_the_join_form(self):
        ways = snl.read_ways(REPO)
        self.assertEqual(len(ways), 7)
        self.assertEqual(snl.way_problems(REPO), [])
        for way in ways:
            self.assertTrue(website.MD_LINK.search(way["start here"]), way["key"])
            self.assertTrue(website.MD_LINK.search(way["starter tasks"]), way["key"])
        form = (REPO / ".github" / "ISSUE_TEMPLATE" / "join.yml").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"(?m)^      label: (.+)$", form), list(join_form.FIELDS.values()))
        boxes = re.findall(r"(?m)^        - label: (.+)$", form)
        self.assertEqual(boxes[:5], list(join_form.INTERESTS.values()))
        self.assertEqual(boxes[5:12], [w["title"] for w in ways])
        self.assertEqual(re.findall(r"(?m)^        - (?!label)(.+)$", form), list(join_form.SETUPS.values()))
        self.assertEqual(dict(website.JOIN_INTERESTS), join_form.INTERESTS)
        self.assertEqual(dict(website.JOIN_SETUPS), join_form.SETUPS)
        self.put(snl.WAYS_FILE, "## A\n<!-- way: a -->\n**In short:** x\n\n## B\n<!-- way: a -->\n")
        problems = "\n".join(snl.way_problems(self.root))
        self.assertIn("'A' is missing good for", problems)
        self.assertIn("'a' appears twice", problems)

    def test_join_saves_a_public_profile_without_contact_details(self):
        self.ways_file()
        code, out = self.cli("join", "--handle", "dee", "--name", "Dee", "--expertise", "transit planning; GIS",
                             "--background", "Planning  student", "--interests", "Housing,mobility",
                             "--ways", "fact-check, write-brief")
        self.assertEqual(code, 0, out)
        dee = snl.read_people(self.root / snl.PEOPLE_FILE)["dee"]
        self.assertEqual((dee["level"], dee["expertise"], dee["background"], dee["interests"], dee["ways"]),
                         ("member", ["transit planning", "GIS"], "Planning student", ["housing", "mobility"],
                          ["fact-check", "write-brief"]))
        self.assertEqual(self.errors(), "")
        self.assertIn("Updated", self.cli("join", "--handle", "DEE", "--name", "Dee B", "--ways", "build")[1])
        dee = snl.read_people(self.root / snl.PEOPLE_FILE)["dee"]
        self.assertEqual((dee["name"], dee["ways"], dee["expertise"]), ("Dee B", ["build"], ["transit planning", "GIS"]))
        for flag, value in (("--background", "write to dee@example.org"), ("--background", "call 206-555-0100"),
                            ("--expertise", "see https://example.org"), ("--background", "I'm @dee on Discord"),
                            ("--expertise", "a;b;c;d;e;f;g"), ("--background", "x" * 201),
                            ("--interests", "sports"), ("--ways", "juggling")):
            code, _ = self.cli("join", "--handle", "eve", "--name", "Eve", flag, value)
            self.assertIn("can't be saved", str(code), (flag, value))
        self.assertNotIn("eve", snl.read_people(self.root / snl.PEOPLE_FILE))
        people = json.loads(snl.read(self.root / snl.PEOPLE_FILE))
        people["contributors"][0]["background"] = "email ann@example.org"  # edited by hand
        self.put(snl.PEOPLE_FILE.as_posix(), json.dumps(people))
        self.assertIn("'ann': the profile holds an email", self.errors())

    def join_body(self, **change):
        values = {"name": "Dee Example", "expertise": "transit planning; GIS", "background": "Planning student",
                  "interests": "- [X] Housing\n- [ ] Technology\n- [X] Made up", "ways":
                  "- [X] Check facts\n- [ ] Start a new question\n- [X] Write a policy brief",
                  "setup": "An AI assistant on my computer",
                  "confirm": "- [X] I understand my GitHub username and everything above will be public."}
        values.update(change)
        return "\n\n".join(f"### {join_form.FIELDS[k]}\n\n{v or '_No response_'}" for k, v in values.items())

    def test_join_form_adds_a_profile_and_replies_with_where_to_start(self):
        self.ways_file()
        self.put("INDEX.md", snl.index_text(self.root))
        send = lambda login="dee", **c: join_form.record(self.root, login, claim_form.parse_form(
            self.join_body(**c), join_form.FIELDS))
        done = send()
        self.assertEqual((done["handle"], done["status"], done["ways"], done["setup"]),
                         ("dee", "added", ["fact-check", "write-brief"], "computer"))
        dee = snl.read_people_safely(self.root)["dee"]
        self.assertEqual((dee["name"], dee["level"], dee["interests"], dee["expertise"]),
                         ("Dee Example", "member", ["housing"], ["transit planning", "GIS"]))
        reply = join_form.reply_for(self.root, done, "https://github.com/o/r")
        self.assertIn("Welcome", reply)
        self.assertIn("**Check facts:**", reply)
        self.assertIn("**Write a policy brief:**", reply)
        self.assertNotIn("**Improve the website and tools:**", reply)
        self.assertIn("way C", reply)
        self.assertIn("/compare/main...new-members", reply)
        self.assertEqual(self.errors(index=False), "")
        self.assertEqual(send(ways="- [X] Review others' work")["status"], "updated")
        for change, why in ((dict(background="mail dee@example.org"), "email"),
                            (dict(name="@someone"), "@username"),
                            (dict(confirm="- [ ] I understand"), "Before you send"),
                            (dict(expertise="", background="", interests="", ways=""), "already on the member list"),
                            (dict(expertise="a;b;c;d;e;f;g"), "at most 6")):
            with self.assertRaises(claim_form.Refused) as caught:
                send(**change)
            self.assertIn(why, str(caught.exception))
        with self.assertRaises(claim_form.Refused):
            send(login="bad name")

    def test_join_form_workflow_never_puts_form_text_in_a_command(self):
        workflow = (REPO / ".github" / "workflows" / "join-form.yml").read_text(encoding="utf-8")
        self.assertNotIn("github.event.issue.body", workflow)
        self.assertNotIn("${{ github.event.issue.title", workflow)
        self.assertIn("python -I tools/join_form.py", workflow)

    def test_get_involved_page(self):
        self.ways_file()
        self.put("library/questions/q/README.md", question())
        with tempfile.TemporaryDirectory() as tmp:
            out, home = self.build_site(tmp)
            page = (out / "join.html").read_text(encoding="utf-8")
        self.assertIn('href="join.html"', home)
        self.assertIn('id="joinform"', page)
        self.assertIn("/issues/new?template=join.yml", page)
        for way in snl.read_ways(self.root):
            self.assertIn(f'data-way="{way["key"]}"', page)
            self.assertIn(f'name="ways" value="{way["key"]}"', page)
        self.assertIn("python tools/snl.py serve", page)
        self.assertIn("Everything you send is public", page)

    def test_serve_notices_saved_files_but_not_its_own_output(self):
        self.put("library/questions/q/README.md", question())
        before = snl.site_stamp(self.root)
        self.put("site/index.html", "built")
        self.put(".git/HEAD", "ref")
        self.assertEqual(snl.site_stamp(self.root), before)
        self.put("library/questions/q/notes.md", "new")
        self.assertNotEqual(snl.site_stamp(self.root), before)

    def test_cloud_setup_acts_only_in_cloud_sessions(self):
        calls = []
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            cloud_setup.main({}, run_install=lambda: calls.append(1) or "")
        self.assertEqual((calls, out.getvalue()), ([], ""))
        with mock.patch("sys.stdout", out), mock.patch.object(cloud_setup, "missing", side_effect=[["numpy"], []]):
            cloud_setup.main({"CLAUDE_CODE_REMOTE": "true"}, run_install=lambda: calls.append(1) or "")
        self.assertEqual(calls, [1])
        self.assertIn("raw/ folders are empty", out.getvalue())
        self.assertIn("Installed Python packages: numpy", out.getvalue())
        with mock.patch("sys.stdout", out), mock.patch.object(cloud_setup, "missing", return_value=["numpy"]):
            self.assertEqual(cloud_setup.main({"CLAUDE_CODE_REMOTE": "true"}, run_install=lambda: "pip failed: offline"), 0)
        self.assertIn("not installed: numpy (pip failed: offline)", out.getvalue())

    def test_requirements_cover_every_package_the_library_imports(self):
        listed = set(cloud_setup.requirements())
        heavy = {"geopandas", "r5py", "osmium"}  # named in requirements.txt's comment, installed by hand
        self.assertEqual(heavy & listed, set())
        for name in heavy:
            self.assertIn(name, (REPO / "requirements.txt").read_text(encoding="utf-8"))
        files = subprocess.run(["git", "ls-files", "*.py"], cwd=REPO, capture_output=True, text=True).stdout.split()
        local = {Path(f).stem for f in files}
        imported = set()
        for f in files:
            for line in (REPO / f).read_text(encoding="utf-8", errors="replace").splitlines():
                found = (re.match(r"\s*import\s+([A-Za-z_]\w*)\s*(?:$|[,.#]|as\s)", line)
                         or re.match(r"\s*from\s+([A-Za-z_]\w*)[\w.]*\s+import\s", line))
                if found:
                    imported.add(found.group(1))
        unknown = imported - set(sys.stdlib_module_names) - local - listed - heavy - {"__future__"}
        self.assertEqual(unknown, set(), "add these to requirements.txt, or to its hand-installed list")

    def test_cloud_hook_runs_the_setup_only_in_the_cloud(self):
        hook = json.loads((REPO / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"][0]["hooks"][0]
        self.assertIn('"$CLAUDE_CODE_REMOTE" = "true"', hook["command"])
        self.assertIn("tools/cloud_setup.py", hook["command"])
        self.assertTrue(hook["command"].endswith("exit 0"))
        self.assertIn("/requirements.txt", (REPO / ".github/CODEOWNERS").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
