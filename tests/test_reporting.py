import json
import tempfile
import unittest
from pathlib import Path

from secureloop.reporting import Run, compare, make_candidate, read_manifest, read_review_links, render


class ReportingTests(unittest.TestCase):
    def test_four_scanners_normalize_without_secret_or_request_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            reports = {
                "semgrep": {"results": [{"check_id": "sql", "path": "/tmp/one/routes/login.ts",
                                         "start": {"line": 8}, "extra": {"severity": "ERROR", "fingerprint": "abc"}}],
                            "errors": [], "paths": {"scanned": ["routes/login.ts"]}},
                "gitleaks": [{"RuleID": "generic-api-key", "File": "services/api/config.py",
                              "StartLine": 4, "Commit": "abc123", "Fingerprint": "safe-id",
                              "Secret": "NEVER_PUBLISH_THIS_SECRET", "Match": "NEVER_PUBLISH_THIS_SECRET"}],
                "trivy": {"Results": [{"Target": "image:1", "Vulnerabilities": [
                    {"VulnerabilityID": "CVE-1", "PkgName": "demo", "InstalledVersion": "1",
                     "Severity": "HIGH", "Description": "NEVER_PUBLISH_THIS_SECRET"}]}]},
                "zap": {"site": [{"@name": "http://127.0.0.1:3000", "alerts": [
                    {"pluginid": "42", "riskdesc": "Medium", "instances": [
                        {"method": "GET", "uri": "http://127.0.0.1:3000/search?token=NEVER_PUBLISH_THIS_SECRET",
                         "param": "q", "evidence": "NEVER_PUBLISH_THIS_SECRET"}]}]}]},
            }
            entries = []
            for scanner, data in reports.items():
                (root / f"{scanner}.json").write_text(json.dumps(data))
                entries.append({"target": "lab", "scanner": scanner, "scope": scanner,
                                "config": "test", "status": "complete", "path": f"{scanner}.json"})
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"schema_version": 1, "reports": entries}))
            runs = read_manifest(manifest)
            self.assertEqual([len(run.candidates) for run in runs], [1, 1, 1, 1])
            output = render(runs, runs, *compare(runs, runs), {})
            self.assertNotIn("NEVER_PUBLISH_THIS_SECRET", output)
            self.assertNotIn("?token=", output)
            self.assertIn("routes/login.ts:8", output)
            self.assertIn("GET /search [q]", output)

    def test_missing_failed_or_zero_target_run_cannot_claim_resolution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "old.json").write_text(json.dumps({"results": [
                {"check_id": "sql", "path": "routes/login.ts", "start": {"line": 4},
                 "extra": {"severity": "ERROR"}}], "errors": [],
                "paths": {"scanned": ["routes/login.ts"]}}))
            (root / "empty.json").write_text(json.dumps({"results": [], "errors": [],
                                                           "paths": {"scanned": []}}))
            def manifest(name, report):
                path = root / name
                path.write_text(json.dumps({"schema_version": 1, "reports": [
                    {"target": "lab", "scanner": "semgrep", "scope": "code", "config": "same",
                     "status": "complete", "path": report}]}))
                return read_manifest(path)
            before = manifest("before.json", "old.json")
            no_scan = manifest("after.json", "empty.json")
            changes, gaps = compare(before, no_scan)
            self.assertEqual(changes, [])
            self.assertEqual(len(gaps), 1)
            changes, gaps = compare(before, [])
            self.assertEqual(changes, [])
            self.assertIn("current run missing", gaps[0])
            missing_file = manifest("missing.json", "not-created.json")
            changes, gaps = compare(before, missing_file)
            self.assertEqual(changes, [])
            self.assertEqual(len(gaps), 1)

    def test_comparable_runs_classify_new_still_and_no_longer_reported(self):
        before = Run("lab", "semgrep", "code", "same", "complete", "before.json")
        after = Run("lab", "semgrep", "code", "same", "complete", "after.json")
        before.candidates = [make_candidate(before, "old", "a.py:1", "ERROR"),
                             make_candidate(before, "shared", "b.py:2", "WARNING")]
        after.candidates = [make_candidate(after, "shared", "b.py:2", "WARNING"),
                            make_candidate(after, "new", "c.py:3", "ERROR")]
        changes, gaps = compare([before], [after])
        self.assertEqual({kind for kind, _ in changes},
                         {"New", "Still reported", "No longer reported"})
        self.assertEqual(gaps, [])
        after.config = "different"
        changes, gaps = compare([before], [after])
        self.assertEqual(changes, [])
        self.assertEqual(len(gaps), 2)

    def test_review_links_require_an_explicit_finding_for_the_same_target(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "links.csv"
            path.write_text("target,scanner,rule,location,finding_id\n"
                            "lab,semgrep,sql,routes/login.ts:4,SL-001\n")
            register = {"SL-001": {"application": "lab", "status": "Fixed"}}
            links = read_review_links(path, register)
            self.assertEqual(links[("lab", "semgrep", "sql", "routes/login.ts:4")], "SL-001")
            register["SL-001"]["application"] = "another-target"
            with self.assertRaises(ValueError):
                read_review_links(path, register)


if __name__ == "__main__":
    unittest.main()
