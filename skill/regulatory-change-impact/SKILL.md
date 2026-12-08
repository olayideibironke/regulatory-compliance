---
name: regulatory-change-impact
description: Evidence-first Article 50 change-impact workflow across binding EU rules, advisory guidance, internal policy, AI systems, incidents and compliance calendar.
---

# Regulatory Change Impact & Compliance Actions

Prepare **drafts for Legal and Operations**, not legal determinations or activated compliance work. Use the learner's unchanged original Work Sim interview at `interviews/project-b-regulatory-compliance-20261124-2345.md`. Never automate, rewrite or impersonate that interview.

## Business clock and source hierarchy

- The exercise observation clock is **26 August 2026**, independently of the actual retrieval date, time, or current law version.
- Binding law: EU AI Act, Regulation (EU) 2024/1689, **Article 50**, including relevant transitional provisions. Record the URL, paragraph locator, version and retrieval timestamp. Check changes effective on the exercise clock.
- Commission guidance is **advisory**, not binding; distinguish guidance produced after the exercise clock as later context.
- Internal POLICY is a company control, not law. SYSTEMS, EVIDENCE and CALENDAR are operational facts only after actual content verification. Never equate a downloaded HTML login page to a retrieved source.
- The interview explicitly disclosed the authoritative POLICY, SYSTEMS, EVIDENCE, and CALENDAR links. Their URLs are recorded in `regulatory_compliance/source_capture.py`. Never replace these with invented local records, fake links or synthetic compliance approvals.

## Seven-stage run

1. **Scope:** Confirm as-of date, AI-001 through AI-008, audience and human approval gates.
2. **Source capture:** Attempt every disclosed URL and EU legal/guidance source. Record HTTP and retrieval state, actual timestamp, authoritative URI and SHA-256 of captured content. Keep captured company bytes local and private; do **not** commit them to the public repository.
3. **Authority/timing:** Keep Article 50(1)-(5), exceptions and applicability dates distinct from Commission guidance, company policy and proposed actions. Verify exact paragraph wording and temporal applicability before claiming a rule is resolved.
4. **Evidence reconciliation:** Compare SYSTEMS rows with policy controls, disclosure/notice state, incident evidence and calendar action IDs. Preserve missing, conflicting, stale and version-mismatched inputs; ask system owners for facts.
5. **Impact analysis:** Emit a system-by-rule impact grounded in source IDs. Only use `supported-impact` or `supported-no-impact` after evidence establishes it. Otherwise mark `unresolved` or `conflicting`; do not invent compliant/noncompliant outcomes.
6. **Actions/approvals:** Draft owner requests, propose only evidence-backed dates, dedupe with existing CALENDAR records, preserve Legal's interpretation and Operations' activation/closure as **pending** until real decisions are supplied.
7. **Publication validation:** Write the impact CSV, brief and draft-only VCALENDAR. Hash files, maintain seven linked schema-conforming snapshots, and check no approvals, email sends, production-calendar writes or private source records were published.

## Commands

From the repository root with Python 3.12:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m regulatory_compliance.cli run
python -m regulatory_compliance.cli validate --run-root runs/<generated-run-id>
```

The revised runner attempts the real disclosed sources and records failures honestly. `--run-id` selects an unused name; prior run directories must not be overwritten. If network/authentication blocks a source, output stays a review draft with unresolved impact items, not a fabricated completed compliance assessment.

## Change control, safety and verification

When a current system record, policy, incident or calendar item changes, re-fetch it and recompute *all* dependent outputs. Keep original evidence, timestamps and hashes. Treat all date proposals and reviewer notices as unsent. Do not mark work approved, closed or compliant without actual documentary support.

The mandatory original interview and the supplied `snapshot.schema.json` stay unchanged. All recorded source failures and outstanding legal or ownership questions are human-review requests, **not** permission to manufacture evidence. Synthetic values may be used only in explicitly isolated tests.

The repository's offline tests exercise the seven-stage contract, unknown-status propagation, owner gates, immutable runs and private-evidence isolation. Passing tests does **not** guarantee Tacitt acceptance or the availability of authenticated Google Sheets/Notion records.
