import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
sys.dont_write_bytecode = True
import snl  # noqa: E402

SOURCES = ("## Sources\n\n| Claim | Source | Locator | Retrieved | Opened by |\n"
           "| --- | --- | --- | --- | --- |\n| c | s | p1 | 2026-12-04 | ann |\n")
PEOPLE = [{"handle": "ann", "level": "member", "topics": []},
          {"handle": "bo", "level": "domain-reviewer", "topics": ["housing"]},
          {"handle": "cy", "level": "trusted", "topics": []}]
# Fake keys are assembled at run time so this file does not trip the checker itself.
AWS = "AKIA" + "A" * 16


def question(owner="ann", status="internal", extra=""):
    body = "".join(f"## {n}\n\ntext\n\n" for n in snl.SECTIONS["question"])
    return (f"---\ntitle: t\ntype: question\nstatus: {status}\nowner: {owner}\n"
            f"human_cleaned_by: {owner}\npriority: housing\nqueue: foundational\n{extra}---\n{body}{SOURCES}")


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
        self.put("library/questions/q/README.md", question().replace("| c | s | p1 |", "| c | TODO | p1 |"))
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

    # PDFs and the index

    def test_pdf_fails(self):
        self.put("library/questions/q/README.md", question())
        self.put("library/questions/q/paper.pdf", b"%PDF-1.7")
        self.assertIn("paper.pdf: PDFs are not stored here", self.errors())

    def test_stale_index_fails(self):
        self.put("library/questions/q/README.md", question())
        self.assertIn("INDEX.md is out of date", self.errors(index=False))
        self.assertEqual(self.errors(index=True), "")


if __name__ == "__main__":
    unittest.main()
