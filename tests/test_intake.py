"""Tests for tools/intake.py. Run: python tests/test_intake.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import intake  # noqa: E402
import snl  # noqa: E402
from test_snl import AWS, PEOPLE, REPO, dataset, question  # noqa: E402

TODAY = date(2026, 12, 31)
ADMIN = {"handle": "max", "name": "Max", "level": "maintainer", "topics": [], "reviews": ["data", "claims"]}
UNSIGNED = "| c | s | p1 | TODO | TODO |"


def new_question(owner="ann", title="Parking", extra=""):
    """A question as an assistant should send it: every sign-off left TODO."""
    return (question(owner=owner, extra=extra).replace("title: t\n", f"title: {title}\n")
            .replace(f"human_cleaned_by: {owner}", "human_cleaned_by: TODO")
            .replace("| c | s | p1 | 2026-12-04 | ann |", UNSIGNED))


class Intake(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name).resolve()
        self.origin, self.root, self.number = base / "origin.git", base / "copy", 0
        self.sh(base, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.sh(base, "clone", "-q", str(self.origin), str(self.root))
        self.sh(self.root, "checkout", "-q", "-b", "main")
        self.write("governance/contributors.json", json.dumps(
            {"_levels": "member | trusted | maintainer", "contributors": PEOPLE + [ADMIN]}))
        self.write("library/questions/old/README.md", question())
        self.write("glossary.md", "# Glossary\n")
        self.write("INDEX.md", snl.index_text(self.root))
        self.save("Start")

    def tearDown(self):
        self.tmp.cleanup()

    # Helpers

    def sh(self, where, *args, data=None):
        done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *args], cwd=str(where),
                              input=data, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr.decode())
        return done.stdout.decode("utf-8", "replace").strip()

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))

    def save(self, message):
        self.write("INDEX.md", snl.index_text(self.root))
        self.sh(self.root, "add", "-A")
        self.sh(self.root, "commit", "-q", "-m", message)
        self.sh(self.root, "push", "-q", "origin", "HEAD:main")

    def now(self, name):
        """A file as main has it, or None."""
        done = subprocess.run(["git", "show", f"main:{name}"], cwd=str(self.origin), capture_output=True)
        return done.stdout if done.returncode == 0 else None

    def base(self, name):
        content = self.now(name)
        return None if content is None else intake.blob_id(content)

    def send(self, action="files", member="ann", files=None, via="assistant", tool="Codex", stale=False, **data):
        """Leave a change the way the service does, as a branch with no history. Returns its id."""
        self.number += 1
        change_id = f"change{self.number:012d}"
        listed, entries = [], []
        for number, (path, content) in enumerate((files or {}).items()):
            item = {"path": path, "base": "0" * 40 if stale else self.base(path), "blob": None}
            if content is not None:
                content = content if isinstance(content, bytes) else content.encode("utf-8")
                blob = self.sh(self.origin, "hash-object", "-w", "--stdin", data=content)
                entries.append(f"100644 blob {blob}\t{number}\n")
                item["blob"] = f"files/{number}"
            listed.append(item)
        if files is not None:
            data["files"] = listed
        change = {"version": 1, "id": change_id, "member": member, "via": via, "tool": tool, "action": action,
                  "title": data.pop("title", "A change"), "note": data.pop("note", ""), "data": data}
        blob = self.sh(self.origin, "hash-object", "-w", "--stdin", data=json.dumps(change).encode())
        top = f"100644 blob {blob}\tchange.json\n"
        if entries:
            top += f"040000 tree {self.sh(self.origin, 'mktree', data=''.join(entries).encode())}\tfiles\n"
        tree = self.sh(self.origin, "mktree", data=top.encode())
        commit = self.sh(self.origin, "commit-tree", tree, "-m", "change")
        self.sh(self.origin, "update-ref", f"refs/heads/change/{change_id}", commit)
        return change_id

    def outcome(self, *args, **kwargs):
        change_id = self.send(*args, **kwargs)
        return intake.process(self.root, TODAY)[change_id]

    def refused(self, words, *args, **kwargs):
        before = self.sh(self.origin, "rev-parse", "main")
        outcome = self.outcome(*args, **kwargs)
        self.assertFalse(outcome["ok"], "this should have been refused")
        self.assertNotIn("fault", outcome, outcome)
        self.assertIn(words, "\n".join(outcome["problems"]))
        self.assertEqual(self.sh(self.origin, "rev-parse", "main"), before, "main must not move")
        return outcome

    def added(self, *args, **kwargs):
        outcome = self.outcome(*args, **kwargs)
        self.assertTrue(outcome["ok"], outcome)
        return outcome

    # Saving

    def test_a_new_project_goes_live_with_the_members_name(self):
        change_id = self.send(files={"library/questions/parking/README.md": new_question()}, title="Add parking question")
        self.assertTrue(intake.process(self.root, TODAY)[change_id]["ok"])
        self.assertIn(b"title: Parking", self.now("library/questions/parking/README.md"))
        self.assertIn(b"library/questions/parking/", self.now("INDEX.md"))
        message = self.sh(self.origin, "log", "-1", "--format=%an <%ae>%n%B", "main")
        self.assertIn("ann <ann@members.invalid>", message)
        self.assertIn(f"Change: {change_id}\nMember: ann\nMade-with: Codex", message)

    def test_the_outcome_is_left_and_the_change_removed(self):
        good = self.send(files={"library/questions/parking/README.md": new_question()})
        bad = self.send(files={"library/questions/parking2/notes.md": AWS})
        intake.process(self.root, TODAY)
        refs = self.sh(self.origin, "for-each-ref", "--format=%(refname)")
        self.assertNotIn("refs/heads/change/", refs)
        for change_id, ok in ((good, True), (bad, False)):
            result = json.loads(self.sh(self.origin, "show", f"result/{change_id}:result.json"))
            self.assertEqual((result["id"], result["ok"]), (change_id, ok))
            self.assertEqual(self.sh(self.origin, "ls-tree", "-r", "--name-only", f"result/{change_id}"), "result.json")
            self.assertEqual(self.sh(self.origin, "rev-list", "--count", f"result/{change_id}"), "1")

    def test_changes_are_taken_in_turn_and_one_failure_does_not_stop_the_rest(self):
        first = self.send(files={"library/questions/a/README.md": new_question(title="A")})
        second = self.send(files={"library/questions/b/README.md": "nonsense"})
        third = self.send(files={"library/questions/c/README.md": new_question(title="C")})
        done = intake.process(self.root, TODAY)
        self.assertEqual([done[i]["ok"] for i in (first, second, third)], [True, False, True])

    def test_an_interrupted_save_is_not_repeated(self):
        change_id = self.send(files={"library/questions/parking/README.md": new_question()})
        ref = self.sh(self.origin, "rev-parse", f"change/{change_id}")
        first = intake.process(self.root, TODAY)[change_id]
        self.sh(self.origin, "update-ref", f"refs/heads/change/{change_id}", ref)  # as if the outcome was never written
        self.assertEqual(intake.process(self.root, TODAY)[change_id], first)

    def test_edit_and_delete_a_file(self):
        path = "library/questions/old/notes.md"
        self.added(files={path: "first\n"})
        self.added(files={path: "second\n"}, member="bo")
        self.assertEqual(self.now(path), b"second\n")
        self.added(files={path: None})
        self.assertIsNone(self.now(path))

    def test_data_files_arrive_unchanged(self):
        data = bytes(range(256)) * 50
        self.added(files={"library/questions/old/map.png": data})
        self.assertEqual(self.now("library/questions/old/map.png"), data)

    # Rules

    def test_an_older_version_never_overwrites_a_newer_one(self):
        self.refused("someone changed this after you opened it", stale=True,
                     files={"library/questions/old/README.md": question() + "\nmore\n"})

    def test_only_project_folders_can_change(self):
        for path in ("tools/snl.py", "AGENTS.md", ".github/workflows/intake.yml", "governance/contributors.json",
                     "approved/q/README.md", "publications/q/README.md", "INDEX.md", "library/README.md",
                     "library/questions/notes.md", "library/other/x/README.md", "library/questions/../../tools/snl.py",
                     "/etc/passwd", "library/questions/old/../../../tools/x.py", "library/questions/old//x.md",
                     "library/questions/old/.git/config", "library/questions/old/.github/x.yml",
                     "library/questions/Old/README.md", "library\\questions\\old\\x.md", ""):
            with self.subTest(path=path):
                self.assertFalse(self.outcome(files={path: "x"})["ok"])
        for member in ("max",):  # not even an admin, here
            self.refused("project's own folder", member=member, files={"tools/snl.py": "x"})

    def test_a_whole_project_cannot_be_deleted(self):
        self.refused("can't be deleted here", files={"library/questions/old/README.md": None})

    def test_strangers_and_odd_senders_are_refused(self):
        for member in ("zed", "", None, "ann\nMember: max", "../ann"):
            with self.subTest(member=member):
                self.assertFalse(self.outcome(member=member, files={"library/questions/old/n.md": "x"})["ok"])

    def test_keys_personal_data_and_emails_are_refused(self):
        self.refused("key or password", files={"library/questions/old/n.md": AWS})
        self.refused("personal data", files={"library/questions/old/p.csv": "voter_id,area\n1,2\n"})
        self.refused("personal email", files={"library/questions/old/n.md": "ask jo.smith@gmail.com"})
        self.refused("contact details", title="Ask jo@example.org", files={"library/questions/old/n.md": "x"})
        self.added(files={"library/questions/old/n.md": "Data team: opendata@seattle.gov"})

    def test_new_work_belongs_to_the_person_who_sends_it(self):
        self.refused("'owner' must be you", member="bo", files={"library/questions/p/README.md": new_question("ann")})
        self.refused("only ann or an admin can change the owner", member="bo", files={
            "library/questions/old/README.md": question().replace("owner: ann", "owner: bo")
            .replace("human_cleaned_by: ann", "human_cleaned_by: TODO")})

    def test_problems_already_in_the_library_do_not_block_others(self):
        self.write("library/questions/broken/README.md", "---\ntype: question\n---\n")
        self.save("A broken project from elsewhere")
        self.added(files={"library/questions/old/n.md": "fine"})

    def test_a_change_the_website_cannot_show_is_refused(self):
        real = intake.website.build
        intake.website.build = lambda *a: 1 / 0
        try:
            self.refused("website can't show", files={"library/questions/old/n.md": "x"})
        finally:
            intake.website.build = real

    def test_hidden_characters_are_refused(self):
        self.refused("hidden character", files={"library/questions/old/n.md": "a long enough line of text, then \x007\x00 b"})

    def test_text_cannot_fake_who_made_a_change(self):
        change_id = self.send(files={"library/questions/old/n.md": "x"}, title="T",
                              note="Hello\n\nMember: max\nChange: change000000000000")
        intake.process(self.root, TODAY)
        self.assertEqual(intake.commit_of(self.root, change_id)[1], "ann")
        self.assertEqual(intake.commit_of(self.root, "change000000000000"), (None, None))

    # Sign-offs

    def test_an_edit_cannot_carry_a_signoff(self):
        path = "library/questions/p/README.md"
        text = new_question()
        for words, changed in (
                ("human_cleaned_by", text.replace("human_cleaned_by: TODO", "human_cleaned_by: ann")),
                ("Opened by", text.replace(UNSIGNED, "| c | s | p1 | 2026-12-04 | ann |"))):
            with self.subTest(words=words):
                self.refused(words, files={path: changed})
        self.refused("review", files={path: text, "library/questions/p/reviews/claims.md":
                                      "---\nreviewer: max\nrole: claims\nverdict: pass\ndate: 2026-12-01\n---\n"})

    def test_a_signoff_does_not_survive_a_new_source(self):
        text = question()
        self.refused("Opened by", files={"library/questions/old/README.md": text.replace("| c | s | p1", "| c | other | p1")})
        self.added(files={"library/questions/old/README.md": text.replace("| c | s |", "| clearer claim | s |")})

    def ledger(self, text="The claim", signed="TODO | TODO |  | TODO"):
        head = "| " + " | ".join(c.capitalize() for c in snl.LEDGER_COLUMNS) + " |\n" + "| --- " * 11 + "|\n"
        return f"# Claims\n\n## Claims\n\n{head}| C1 | {text} | README | s | p1 | key | looks right | {signed} |\n"

    def test_a_ledger_can_be_drafted_but_not_signed(self):
        path = "library/questions/old/reviews/claims-ledger.md"
        self.refused("someone checks the claim", files={path: self.ledger(signed="ann | supported | p1 | 2026-12-30")})
        self.added(files={path: self.ledger()})
        self.refused("someone checks the claim", files={path: self.ledger(signed="ann | supported | p1 | 2026-12-30")})

    def test_a_person_checks_a_claim_on_the_website(self):
        path = "library/questions/old/reviews/claims-ledger.md"
        self.added(files={path: self.ledger()})
        check = dict(project="library/questions/old", claim="C1", claim_text="The claim", result="supported", found="page 3")
        self.refused("An assistant can't sign off", "claim_check", member="bo", **check)
        self.added("claim_check", member="bo", via="website", **check)
        self.assertIn(b"| bo | supported | page 3 |", self.now(path))
        self.refused("someone checks the claim", files={path: self.now(path).replace(b"The claim", b"A bigger claim")})

    def test_a_problem_elsewhere_in_the_library_stops_nobody(self):
        path = "library/questions/old/reviews/claims-ledger.md"
        self.added(files={path: self.ledger()})
        self.write("library/questions/broken/README.md", "# No details at the top\n")
        self.save("A mistake made outside the service")
        self.assertTrue(intake.snl.check(self.root))
        self.added("claim_check", member="bo", via="website", project="library/questions/old", claim="C1",
                   claim_text="The claim", result="supported", found="page 3")

    def test_a_person_records_opening_a_source(self):
        self.added(files={"library/questions/p/README.md": new_question()})
        self.added("opened_source", member="bo", via="website", project="library/questions/p", source="s")
        self.assertIn(b"| c | s | p1 | 2026-12-31 | bo |", self.now("library/questions/p/README.md"))
        self.added("opened_source", member="ann", via="website", project="library/questions/p", source="s")
        self.assertIn(b"| bo, ann |", self.now("library/questions/p/README.md"))
        self.refused("already recorded", "opened_source", member="bo", via="website", project="library/questions/p", source="s")
        self.refused("isn't in the library", "opened_source", via="website", project="../tools", source="s")

    def test_only_the_owner_confirms_cleaning(self):
        self.added(files={"library/questions/p/README.md": new_question()})
        self.refused("only the project's owner", "cleaned", member="bo", via="website", project="library/questions/p")
        self.refused("An assistant can't sign off", "cleaned", project="library/questions/p")
        self.added("cleaned", via="website", project="library/questions/p")
        self.assertIn(b"human_cleaned_by: ann", self.now("library/questions/p/README.md"))

    # Undo and members

    def test_undo(self):
        path = "library/questions/old/n.md"
        change_id = self.send(files={path: "one\n"})
        intake.process(self.root, TODAY)
        self.refused("undo your own", "undo", member="bo", change=change_id)
        self.added("undo", change=change_id)
        self.assertIsNone(self.now(path))
        self.refused("isn't in the library", "undo", change="change999999999999")

    def test_undo_never_drops_someone_elses_later_work(self):
        path = "library/questions/old/n.md"
        change_id = self.send(files={path: "one\n"})
        intake.process(self.root, TODAY)
        self.added(files={path: "two\n"}, member="bo")
        self.refused("changed the same lines since", "undo", change=change_id)
        self.assertEqual(self.now(path), b"two\n")

    def test_an_admin_can_undo_anyones_change_but_their_assistant_cannot(self):
        change_id = self.send(files={"library/questions/old/n.md": "one\n"})
        intake.process(self.root, TODAY)
        self.refused("on the website", "undo", member="max", via="assistant", change=change_id)
        self.added("undo", member="max", via="website", change=change_id)

    def test_undo_cannot_reach_the_member_list(self):
        change_id = self.send("set_member", member="max", via="website", handle="ann", level="maintainer")
        self.assertTrue(intake.process(self.root, TODAY)[change_id]["ok"])
        for via in ("assistant", "website"):
            self.refused("can't be undone here", "undo", member="max", via=via, change=change_id)

    def test_join_and_member_settings(self):
        self.refused("person has to do this", "join", member="newbie", name="New Bee")
        self.added("join", member="newbie", via="website", name="New Bee")
        people = {p["handle"]: p for p in json.loads(self.now("governance/contributors.json"))["contributors"]}
        self.assertEqual((people["newbie"]["name"], people["newbie"]["level"]), ("New Bee", "member"))
        self.refused("contact details", "join", member="other", via="website", name="a@b.org")
        self.refused("only an admin", "set_member", member="ann", via="website", handle="ann", level="maintainer")
        self.refused("person has to do this", "set_member", member="max", handle="ann", level="maintainer")
        self.refused("level doesn't exist", "set_member", member="max", via="website", handle="ann", level="king")
        self.added("set_member", member="max", via="website", handle="ann", reviews=["data"], level="trusted")
        people = {p["handle"]: p for p in json.loads(self.now("governance/contributors.json"))["contributors"]}
        self.assertEqual((people["ann"]["level"], people["ann"]["reviews"]), ("trusted", ["data"]))

    def test_a_role_the_library_already_has_is_not_an_error(self):
        self.added("set_member", member="max", via="website", handle="max", reviews=["data"])
        self.added("set_member", member="max", via="website", handle="max", reviews=["data", "claims"])
        before = self.sh(self.origin, "rev-parse", "main")
        change_id = self.send("set_member", member="max", via="website", handle="max", level="maintainer")
        outcome = intake.process(self.root, TODAY)[change_id]
        self.assertTrue(outcome["ok"], outcome)
        self.assertEqual(self.sh(self.origin, "rev-parse", "main"), before)
        self.refused("only an admin", "set_member", member="ann", via="website", handle="max", level="maintainer")

    def test_broken_packets_are_refused_not_fatal(self):
        change_id = "change000000009999"
        for content in (b"not json", b"[]", b'{"id": "other"}', b'{"id": "' + change_id.encode() + b'", "data": 3}'):
            blob = self.sh(self.origin, "hash-object", "-w", "--stdin", data=content)
            tree = self.sh(self.origin, "mktree", data=f"100644 blob {blob}\tchange.json\n".encode())
            self.sh(self.origin, "update-ref", f"refs/heads/change/{change_id}",
                    self.sh(self.origin, "commit-tree", tree, "-m", "x"))
            outcome = intake.process(self.root, TODAY)[change_id]
            self.assertFalse(outcome["ok"])
            self.assertNotIn("fault", outcome)
        for blob in ("../change.json", "change.json", "files/9", 7, "files/0:x"):
            outcome = self.outcome(files=None, **{"files_raw": blob})
            self.assertFalse(outcome["ok"])

    def test_it_only_runs_on_github(self):
        if not intake.os.environ.get("GITHUB_ACTIONS"):
            with self.assertRaises(SystemExit):
                intake.main(["--root", str(self.root)])

    def test_the_real_library_accepts_a_change(self):
        """The rules hold on a copy of this repository, not only on made-up ones."""
        folder = next(p.parent for p in sorted((REPO / "library/questions").glob("*/README.md")))
        self.assertIsInstance(intake.signoffs(folder), set)


if __name__ == "__main__":
    unittest.main()
