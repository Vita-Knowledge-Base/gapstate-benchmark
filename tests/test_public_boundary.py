import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
audit_name = "audit_" + "public_repo.py"
SPEC = importlib.util.spec_from_file_location("audit_public_repo", ROOT / audit_name)
AUDIT = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(AUDIT)


class PublicBoundaryTest(unittest.TestCase):
    def test_repository_passes_public_audit(self):
        result = AUDIT.audit_repository(ROOT)
        self.assertEqual(result["status"], "PASS", result["findings"])

    def test_private_filename_is_rejected(self):
        findings = AUDIT.inspect_relative_path(Path("private/gold.jsonl"))
        self.assertTrue(findings)

    def test_absolute_user_path_is_rejected(self):
        marker = "/" + "Users" + "/"
        findings = AUDIT.inspect_text(
            Path("x.md"), "example " + marker + "person/secret/file"
        )
        self.assertTrue(any(item["rule"] == "absolute_user_path" for item in findings))

    def test_secret_pattern_is_rejected(self):
        marker = "api" + "_key="
        findings = AUDIT.inspect_text(
            Path("x.txt"), marker + "abcdefghijklmnopqrstuvwxyz012345"
        )
        self.assertTrue(any(item["rule"] == "credential" for item in findings))

    def test_answer_free_task_package_is_present(self):
        result = AUDIT.audit_repository(ROOT)
        self.assertFalse(
            any(item["rule"].startswith("task_package") for item in result["findings"]),
            result["findings"],
        )
        queries = AUDIT._read_jsonl(ROOT / "tasks/v1.0/queries.jsonl")
        self.assertEqual(len(queries), 100)
        self.assertNotIn("A", queries[0])
        self.assertNotIn("last_A", queries[0])


if __name__ == "__main__":
    unittest.main()

