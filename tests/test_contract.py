import csv
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUN = ROOT / "runs" / "run-20261125T120000Z"


class ContractTests(unittest.TestCase):
    def test_seven_snapshots_and_stage_order(self):
        files = sorted((RUN / "snapshots").glob("*.json"))
        self.assertEqual(len(files), 7)
        self.assertEqual([json.loads(p.read_text())["sequence"] for p in files], list(range(1, 8)))

    def test_csv_headers(self):
        with (ROOT / "deliverables" / "impact-register.csv").open(newline="", encoding="utf-8") as f:
            self.assertEqual(next(csv.reader(f)), ["impact_id", "system_id", "rule_ref", "state", "evidence_ids", "reason", "owner", "proposed_action", "proposed_due_date", "approval_status"])

    def test_calendar_envelope(self):
        text = (ROOT / "deliverables" / "action-calendar.ics").read_text(encoding="utf-8")
        self.assertIn("BEGIN:VCALENDAR", text)
        self.assertIn("VERSION:2.0", text)
        self.assertIn("PRODID:", text)
        self.assertIn("END:VCALENDAR", text)


if __name__ == "__main__":
    unittest.main()
