"""Redacted CSV reconciliation tests; all data in this file are synthetic."""
import hashlib
import tempfile
import unittest
from pathlib import Path

from regulatory_compliance.reconcile import read_rows, reconcile


class ReconciliationTests(unittest.TestCase):
    def test_system_evidence_calendar_links_without_private_values(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            values = {
                "SRC-SYSTEMS": (
                    "system_id,system_name,use_case,owner,provider_role,deployer_role,exposed_group,output_type,current_notice,human_review,evidence_status,evidence_updated_at,record_version\n"
                    "AI-001,Example,Demo,SECRET OWNER,provider,deployer,General,text,Missing,Available,Pending,2026-08-15,v1\n"
                ),
                "SRC-EVIDENCE": (
                    "record_id,system_id,record_type,reported_at,owner,status,evidence_ref,evidence_state,notes\n"
                    "TEST-EV,AI-001,notice-review,2026-08-20,SECRET OWNER,pending,PRIVATE LINK,needs-check,PRIVATE INCIDENT\n"
                ),
                "SRC-CALENDAR": (
                    "action_id,system_id,action,owner,due_date,status,approval_required,source_version\n"
                    "TEST-CAL,AI-001,Review notice,SECRET OWNER,2026-09-03,pending,yes,v1\n"
                ),
            }
            records = []
            for source_id, content in values.items():
                raw = content.encode()
                filename = source_id + ".csv"
                (root / filename).write_bytes(raw)
                records.append({
                    "id": source_id, "retrieval_status": "retrieved",
                    "content_hash": "sha256:" + hashlib.sha256(raw).hexdigest(),
                    "local_reference": filename
                })
            out = reconcile(records, root)
            self.assertEqual(len(out["system_facts"]), 1)
            self.assertEqual(len(out["incident_evidence"]), 1)
            self.assertEqual(len(out["calendar_records"]), 1)
            self.assertEqual(out["evidence_by_sid"]["AI-001"], 1)
            self.assertEqual(out["calendar_by_sid"]["AI-001"], 1)
            self.assertEqual(out["issues"], [])
            safe = str(out)
            for private in ("SECRET OWNER", "PRIVATE LINK", "PRIVATE INCIDENT"):
                self.assertNotIn(private, safe)
            self.assertEqual(out["system_facts"][0]["current_notice"], "Missing")
            self.assertEqual(out["calendar_records"][0]["due_date"], "2026-09-03")

    def test_incorrect_source_hash_is_blocked(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/"data.csv").write_text("system_id,owner\nAI-001,Example\n")
            rows,error=read_rows({
                "id":"SRC-SYSTEMS", "retrieval_status":"retrieved",
                "content_hash":"sha256:"+"0"*64,
                "local_reference":"data.csv"
            },root)
            self.assertEqual(rows,[])
            self.assertIn("hash",error)


if __name__=="__main__":
    unittest.main()
