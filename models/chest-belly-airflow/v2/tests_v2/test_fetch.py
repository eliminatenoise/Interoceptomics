"""The D2 gate of version 2's downloader, in dry runs on a throwaway repository (section 16). No
request is made: a dry run asks nothing of any network."""

import hashlib
import json
import tempfile
import unittest

from tests_v2.gitrepo import Repo

PROTOCOL_FILES = ("PROTOCOL-V2.md", "PROTOCOL-V2-SIMPLE.md", "PROTOCOL-V2.json")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class D2GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(self.tmp.name)
        self.repo.copy_v1()
        self.repo.copy_v2(["fetch.py", "ALLOCATION.json", "pins"])
        for name in PROTOCOL_FILES:
            (self.repo.v2 / name).write_text(f"invented {name}\n", encoding="utf-8")
        self.write_freeze()

    def tearDown(self):
        self.tmp.cleanup()

    def write_freeze(self, **changes):
        doc = {"schema": "interoceptomics-freeze/2", "study": "chest-belly-airflow", "protocol_version": 2,
               "allocation_sha256": sha(self.repo.v2 / "ALLOCATION.json"),
               "protocol_sha256": {name: sha(self.repo.v2 / name) for name in PROTOCOL_FILES}}
        doc.update(changes)
        (self.repo.v2 / "FREEZE.json").write_text(json.dumps(doc), encoding="utf-8")

    def dry_run(self, stage="D2", origin=None):
        kwargs = {} if origin is None else {"origin": origin}
        return self.repo.run(self.repo.v2 / "fetch.py", "--stage", stage, "--dry-run", **kwargs)

    def assertRefused(self, text):
        code, out = self.dry_run()
        self.assertEqual(code, 3, out)
        self.assertIn("REFUSED: stage D2 is closed", out)
        self.assertIn(text, out)
        self.assertIn("No request was made.", out)

    def test_open_when_everything_is_sealed(self):
        self.repo.commit_and_publish()
        code, out = self.dry_run()
        self.assertEqual(code, 0, out)
        self.assertIn("Stage D2 is open", out)
        self.assertIn("Subject3_raw.csv", out)            # a test person
        self.assertNotIn("Subject1_raw.csv", out)         # person 1 is a fitting person
        self.assertIn("68 requests if every file address answers directly, at most 135 if each redirects once, "
                      "and at most 203 if each file is also asked for once more", out)
        self.assertIn("asks the public repository once for the tip of its main branch (git ls-remote)", out)

    def test_pins_stage_is_always_open(self):
        code, out = self.dry_run("pins")
        self.assertEqual(code, 0, out)

    def test_there_is_no_d1_stage(self):
        code, out = self.dry_run("D1")
        self.assertEqual(code, 2, out)

    def test_refused_without_freeze(self):
        (self.repo.v2 / "FREEZE.json").unlink()
        self.repo.commit_and_publish()
        self.assertRefused("there is no FREEZE.json in this folder")

    def test_refused_with_version_1_schema(self):
        self.write_freeze(schema="interoceptomics-freeze/1")
        self.repo.commit_and_publish()
        self.assertRefused("does not have the schema interoceptomics-freeze/2")

    def test_refused_with_another_protocol_version(self):
        self.write_freeze(protocol_version=1)
        self.repo.commit_and_publish()
        self.assertRefused("protocol version 2")

    def test_refused_when_a_protocol_file_changed_after_the_seal(self):
        self.repo.commit_and_publish()
        (self.repo.v2 / "PROTOCOL-V2-SIMPLE.md").write_text("changed\n", encoding="utf-8")
        self.assertRefused("does not name the three protocol files")
        self.assertRefused("PROTOCOL-V2-SIMPLE.md as in this folder is not on the public main branch")

    def test_refused_when_freeze_is_not_public(self):
        (self.repo.v2 / "FREEZE.json").unlink()
        self.repo.commit_and_publish()
        self.write_freeze()
        self.assertRefused("FREEZE.json as in this folder is not on the public main branch")

    def test_refused_when_version_1_has_a_freeze_on_main(self):
        (self.repo.v1 / "FREEZE.json").write_text("{}", encoding="utf-8")
        self.repo.commit_and_publish()
        (self.repo.v1 / "FREEZE.json").unlink()
        self.assertRefused("version 1's folder holds a FREEZE.json on the public main branch")

    def test_refused_when_version_1_has_a_freeze_here(self):
        self.repo.commit_and_publish()
        (self.repo.v1 / "FREEZE.json").write_text("{}", encoding="utf-8")
        self.assertRefused("version 1's folder holds a FREEZE.json in this checkout")

    def test_refused_when_the_allocations_differ(self):
        data = (self.repo.v1 / "ALLOCATION.json").read_bytes()
        (self.repo.v1 / "ALLOCATION.json").write_bytes(data + b"\n")
        self.repo.commit_and_publish()
        self.assertRefused("differs from version 1's ../ALLOCATION.json")

    def test_refused_when_the_allocation_is_not_the_pinned_one(self):
        data = (self.repo.v2 / "ALLOCATION.json").read_bytes()
        (self.repo.v2 / "ALLOCATION.json").write_bytes(data + b"\n")
        self.write_freeze()
        self.repo.commit_and_publish()
        self.assertRefused("does not have the allocation's SHA-256")

    def test_refused_when_origin_is_not_the_public_repository(self):
        self.repo.commit_and_publish()
        code, out = self.dry_run(origin="https://example.invalid/other.git")
        self.assertEqual(code, 3, out)
        self.assertIn("the remote named origin is not the public repository", out)


if __name__ == "__main__":
    unittest.main()
