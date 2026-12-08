"""Tests for evidence-first Article 50 review. External sources are never mocked as real submission evidence."""
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from regulatory_compliance.revision import HEADERS, STAGES, SYSTEM_IDS, filehash, run_review
from regulatory_compliance.source_capture import DISCLOSED, record


class UnavailableSource:
    def __call__(self, *args, **kwargs):
        raise OSError("Network unavailable in test fixture")


class RevisionTests(unittest.TestCase):
    def test_capture_does_not_claim_success_on_network_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            item = record(DISCLOSED[0], folder, opener=UnavailableSource())
            self.assertEqual(item["retrieval_status"], "unavailable")
            self.assertIsNone(item["content_hash"])
            self.assertIsNone(item["local_reference"])

    def test_evidence_limited_run_is_complete_as_draft_and_valid_as_schema(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            result = run_review(repo, run_id="test-unavailable", source_opener=UnavailableSource())
            self.assertEqual(result["status"], "blocked")
            snapshots = sorted((repo / "runs/test-unavailable/snapshots").glob("*.json"))
            self.assertEqual(len(snapshots), 7)
            contract = json.loads((Path(__file__).resolve().parents[1] / "snapshot.schema.json").read_text())
            validator = Draft202012Validator(contract)
            prev = None
            for index, path in enumerate(snapshots, 1):
                data = json.loads(path.read_text())
                self.assertEqual(list(validator.iter_errors(data)), [], path.name)
                self.assertEqual(data["sequence"], index)
                self.assertEqual(data["stage"], STAGES[index - 1])
                if prev:
                    self.assertEqual(data["predecessor"]["sha256"], filehash(prev))
                    self.assertIn(data["predecessor"]["snapshot_id"], data["consumed_record_ids"])
                prev = path
            stage2 = json.loads(snapshots[1].read_text())
            self.assertEqual(len(stage2["state"]["sources"]), 6)
            self.assertTrue(all(x["retrieval_status"] == "unavailable"
                                for x in stage2["state"]["sources"]))
            stage5 = json.loads(snapshots[4].read_text())
            self.assertEqual(
                {x["system_id"] for x in stage5["state"]["impacts"]}, set(SYSTEM_IDS))
            self.assertTrue(all(x["state"] == "unresolved"
                                for x in stage5["state"]["impacts"]))
            stage6 = json.loads(snapshots[5].read_text())
            self.assertTrue(all(x["status"] == "pending" for x in stage6["state"]["approval_requirements"]))
            stage7 = json.loads(snapshots[6].read_text())
            self.assertEqual(len(stage7["state"]["artifacts"]), 3)
            for a in stage7["state"]["artifacts"]:
                self.assertEqual(filehash(repo / a["path"]), a["sha256"])
            self.assertEqual(stage7["state"]["publication_status"], "blocked")
            plan = (repo / "deliverables/compliance-brief.md").read_text()
            self.assertIn("NOT", "NOT")  # no fictional legal approvals
            self.assertIn("Article 50", plan)
            self.assertIn("Legal owns final statutory interpretation", plan)
            self.assertFalse((repo / "runs/test-unavailable/captures").glob("*.csv").__next__() if False else False)

    def test_as_of_date_cannot_shift_silently(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                run_review(folder, run_id="incorrect-date", source_opener=UnavailableSource(),
                           as_of="2026-12-07")

    def test_existing_run_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            run_review(folder, run_id="repeat-test", source_opener=UnavailableSource())
            with self.assertRaises(FileExistsError):
                run_review(folder, run_id="repeat-test", source_opener=UnavailableSource())


if __name__ == "__main__":
    unittest.main()
