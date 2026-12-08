"""User-supplied Quillhaven policy/context tests, separated from Notion retrieval."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from regulatory_compliance.policy_context import (
    CONTEXT, CONTEXT_EVIDENCE_ID, POLICY_EVIDENCE_ID, REVIEW,
    MARKET_ENTRY, assess_context, context_records, policy_records,
)
from regulatory_compliance.revision import run_review


class DisabledNetwork:
    def __call__(self,*args,**kwargs):
        raise OSError("No external access in this test")


class ContextTests(unittest.TestCase):
    def test_all_eight_case_systems_and_roles(self):
        self.assertEqual(len(CONTEXT),8)
        self.assertEqual(CONTEXT["AI-005"]["provider"],"unverified for current release")
        self.assertEqual(MARKET_ENTRY,{"AI-003":"2026-06-01","AI-008":"2026-06-01"})
        self.assertEqual(len(policy_records()),6)
        self.assertEqual(len(context_records()),8)

    def test_key_assessments_are_scoped_not_blanket_compliance(self):
        facts=[{"system_id":sid} for sid in CONTEXT]
        rows=assess_context(facts)
        lookup={(x["system_id"],x["rule_ref"]):x for x in rows}
        self.assertEqual(lookup[("AI-004","Policy/DirectInteraction")]["state"],"supported-impact")
        self.assertEqual(lookup[("AI-007","Policy/DirectInteraction")]["state"],"conflicting")
        self.assertEqual(lookup[("AI-005","Art. 50(3)")]["state"],"unresolved")
        self.assertEqual(lookup[("AI-008","Art. 50(4)")]["state"],"supported-impact")
        self.assertEqual(lookup[("AI-003","Policy/Provenance")]["state"],"conflicting")
        self.assertEqual(lookup[("AI-002","Art. 50(4)")]["state"],"supported-no-impact")
        self.assertTrue(all(x["requires_human_decision"] for x in rows))
        self.assertTrue(all(x["context_date"]=="2026-09-12" for x in rows))

    def test_cannot_promote_context_without_registry(self):
        rows=assess_context([])
        self.assertTrue(all(x["state"]=="unresolved" for x in rows))

    def test_user_source_does_not_replace_unverified_notion(self):
        with tempfile.TemporaryDirectory() as temp:
            repo=Path(temp)
            file=repo/"evidence/USER_SUPPLIED_POLICY_CONTEXT.md"
            file.parent.mkdir()
            file.write_text("POLICY VERSION AI-POL-2026-08-15. September 12 context.")
            result=run_review(repo,run_id="test-case-provenance",
                              source_opener=DisabledNetwork())
            self.assertEqual(result["status"],"blocked")
            sources=result["sources"]
            lookup={s["id"]:s for s in sources}
            self.assertEqual(lookup["SRC-POLICY"]["retrieval_status"],"unavailable")
            self.assertEqual(lookup[POLICY_EVIDENCE_ID]["retrieval_status"],"unverified")
            self.assertEqual(lookup[CONTEXT_EVIDENCE_ID]["retrieval_status"],"unverified")
            self.assertEqual(lookup[CONTEXT_EVIDENCE_ID]["version_metadata"]["authored"],"2026-09-12")
            stage5=json.loads((repo/"runs/test-case-provenance/snapshots/005-impact-analysis.json").read_text())
            self.assertGreater(len(stage5["state"]["impacts"]),8)
            with (repo/"deliverables/impact-register.csv").open(newline="",encoding="utf-8") as fp:
                rows=list(csv.DictReader(fp))
            self.assertTrue(any(x["rule_ref"]=="Policy/DirectInteraction" for x in rows))
            self.assertTrue(all(x["approval_status"]=="pending" for x in rows))
            brief=(repo/"deliverables/compliance-brief.md").read_text()
            self.assertIn("September 12",brief)
            self.assertIn("August 26",brief)
            self.assertIn("AI-008",brief)


if __name__=="__main__":
    unittest.main()
