# Regulatory Change Impact — starter

Build a reusable Skill that connects regulatory changes to company impacts and draft compliance actions.

## Start

1. Read the [formal assignment](https://private-pecorino-70e.notion.site/Project-B-Regulatory-Change-Impact-Compliance-Actions-Learner-assignment-3da0b700541e8152b6d1c638fd1c34fa?source=copy_link) for the work and acceptance requirements.
2. Create your own repository from [this starter](https://github.com/GitRollTraining/regulatory-compliance) using **Fork**, then clone your copy and work there.

## Supplied files

| File | Purpose |
|---|---|
| `README.md` | Starting instructions and links. |
| `snapshot.schema.json` | Public snapshot contract; keep it unchanged. |

Create the Skill, implementation and outputs described in the formal assignment. This starter supplies no business workflow implementation.

## Before you work

**Interview rule.** You conduct the stakeholder interview yourself, and the questions are yours. Do not connect a coding agent or any other AI to the interview to run, script, or automate it. The interview transcript is assessed together with the code; a project whose interview was run by an agent is not scored.

- Export your interview as the original Work Sim Markdown, save one final complete file per session under `interviews/`, and commit and push it with your code. Do not rewrite the export. If the export is unavailable, contact the facilitator.

- Use an Agent Skills-capable coding environment. Choose and document your implementation runtime and dependencies; no runtime or install command is supplied here.
- Follow the [shared course guide for session capture](https://classroom.google.com/c/ODcyMjA4NTkwNDk2/m/ODc0NzI2NzQzMzQ2/details) and verify capture is active before implementation. Keep credentials out of the repository.
- Meet the [stakeholder](https://work-sim.catalyte.ai/s/project-b-regulatory-compliance) to understand the work and relevant business sources. Read those online sources through their intended access route; an unavailable source is not permission to substitute repository data.

## Challenge B revision — live-source audit and Article 50 review (December 2026)

**The original learner interview and the provided `snapshot.schema.json` are unchanged.**
Unlike the earlier blocked stub, the revised workflow attempts the actual four source
URLs disclosed in that interview:

- `POLICY`: original stakeholder Notion policy
- `SYSTEMS`: AI system register Google Sheet
- `EVIDENCE`: incident and disclosure-evidence Google Sheet
- `CALENDAR`: compliance actions Google Sheet

The runner also attempts the authoritative EUR-Lex EU AI Act text and European
Commission guidance. It records attempted URLs, actual retrieval timestamps, HTTP
metadata and SHA-256 hashes if content is captured. HTTP login pages and network
failures are **not** counted as verified evidence. Commission guidance and later
changes must not be confused with binding law effective on the **26 August 2026**
exercise date. Article 50 is treated as a **review hypothesis** until the source
text, policy and system evidence have been reconciled by the appropriate owners.

The former November snapshots are retained unchanged for audit. Their predecessor
hashes do not validate reliably; the updated validator reports this fact instead
of silently marking the original run valid.

### One end-to-end execution

Use Python **3.12** with the dependencies in `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m regulatory_compliance.cli run
```

The runner prints a unique `run_id`. Validate the generated review using:

```powershell
python -m regulatory_compliance.cli validate --run-root runs/<run_id>
```

**Do not type the angle-bracket placeholder literally**: substitute the real
run ID from the previous command. The script writes seven schema-linked
snapshots, `deliverables/impact-register.csv`,
`deliverables/compliance-brief.md`, and
`deliverables/action-calendar.ics`, with no outgoing messages or calendar
writes. Approval remains pending. The outputs remain blocked/partial when
there are missing source facts; no system is declared compliant or unaffected
without record-level evidence.

### Privacy and honest limitations

Real Sheets and Notion may require authorization or may not be reachable from
a CI runner. Raw captured responses can contain confidential company or
personal information. They are therefore saved **locally** under the run's
`captures/` directory, which is ignored by git; do not commit these contents
to this public repository. The code outputs redacted review drafts and
source metadata rather than copying contact or incident details. A
successful download alone does not prove policy/system compliance.

The current review models unresolved cases for the eight system IDs,
AI-001 through AI-008, until their real fields and conflicting evidence are
verified. To fully close the assignment, a reviewer must reconcile those
source records and confirm Legal and Operations decisions. The previously
reported Tacitt score (69/100) has **not** been reassessed in this workflow.

The Agent Skill instructions are at
[`skill/regulatory-change-impact/SKILL.md`](skill/regulatory-change-impact/SKILL.md).

## December 7 follow-up: user-supplied case policy and retrospective context

The learner supplied the full policy and operating-context text directly in chat.
The verbatim case text is preserved as
[`evidence/USER_SUPPLIED_POLICY_FULL.md`](evidence/USER_SUPPLIED_POLICY_FULL.md),
with a provenance-aware summary at
[`evidence/USER_SUPPLIED_POLICY_CONTEXT.md`](evidence/USER_SUPPLIED_POLICY_CONTEXT.md).
The policy version is `AI-POL-2026-08-15`. The supplemental operating-context
revision is `RC-CONTEXT-2026-09-12-R1`; it was authored on **September 12,
2026** about the **August 26, 2026** observation date. Its content may help
interpret the case retrospectively but must **not** be mislabeled as an August
26 contemporaneous capture.

The review script records the two user-supplied evidence IDs separately from
the original Notion URL's retrieval status. In particular, downloading a
generic Notion HTML page does **not** verify the policy body. Every assessment
remains for Legal and Operations review, and existing dates and system evidence
states are preserved rather than silently changed.

This supplemental text enables specific, conditional impact-register findings
instead of eight undifferentiated unknowns. Examples include AI-004's
missing internal first-interaction notice; AI-007's REC-008 notice/capture
conflict; AI-003's REC-003 published-copy provenance conflict; AI-005's
unknown biometric function, supplier and market-entry status; and AI-008's
potentially authentic-looking altered presenter videos and unapproved exception.
AI-002 and AI-006 are private staff use under the stated context. These are
**scoped preliminary findings**, not final regulatory compliance certificates.

The supplied company context distinguishes licensed third-party supplier
products from Quillhaven's deployer role for seven systems, and records
June 1, 2026 EU market entry for the licensed AI-003/008 generator products.
Whether Article 50(2)'s transitional deadline concerns their suppliers is a
separate Legal verification question; these dates must not be converted into
provider duties for Quillhaven without additional evidence.

The updated runner writes a rule-specific register and links each finding to
source IDs, while retaining policy gaps, evidence conflicts, approvals pending,
the original interviewer export and the unchanged schema. Do not publish a
final Legal opinion or treat automated tests as an approval.
