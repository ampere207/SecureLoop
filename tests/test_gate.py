import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from scripts.day9_evidence import write_zap_plan
from secureloop.gate import evaluate


POLICY = Path("config/ci/day9-policy.json")
FIXTURES = Path("tests/fixtures/day9")


class GateTests(unittest.TestCase):
    def test_reviewed_fixed_source_passes(self):
        self.assertEqual(evaluate(POLICY, FIXTURES / "pass-manifest.json"), [])

    def test_new_candidate_blocks(self):
        errors = evaluate(POLICY, FIXTURES / "block-manifest.json")
        self.assertTrue(any("new candidate" in error for error in errors))

    def test_missing_expected_file_blocks(self):
        errors = evaluate(POLICY, FIXTURES / "incomplete-manifest.json")
        self.assertTrue(any("expected files not scanned" in error for error in errors))

    def test_runtime_plan_only_requests_the_local_root(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            write_zap_plan(root, "juice-shop")
            plan = (root / "juice-shop-zap-plan.yaml").read_text()
            self.assertIn("http://127.0.0.1:3000/", plan)
            self.assertEqual(plan.count("method: GET"), 1)
            self.assertNotIn("type: spider", plan)
            self.assertNotIn("type: activeScan", plan)


if __name__ == "__main__":
    unittest.main()
