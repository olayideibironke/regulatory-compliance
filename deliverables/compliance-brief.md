# Article 50 Regulatory Change Impact — review draft

- Exercise as-of date: **2026-08-26**; retrieval attempts use actual UTC timestamps.
- Run ID: `run-20261208T002012154634Z`
- Status: **BLOCKED**; no compliance clearance or approval granted.
- Scope: eight stated system IDs (AI-001 to AI-008), pending register verification.

## Authority hierarchy
Binding: [EUR-Lex Article 50](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng).
Advisory: [Commission guidance](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act).
Internal control: [policy](https://private-pecorino-70e.notion.site/Project-2-Regulatory-Compliance-Current-Internal-Policies-3ba0b700541e81f09998d48f3b1c2856).
Company system, incident and action-calendar records are operational evidence, not binding law.
Guidance published after the exercise date must be distinguished from as-of information.

## Article 50 issue inventory — conditional legal review, not system findings
- Art. 50(1): Direct interaction with natural persons: provider transparency duty; exceptions require Legal interpretation
- Art. 50(2): Provider marking/detection for synthetic audio, image, video or text; verify transitional applicability
- Art. 50(3): Deployer disclosure for emotion recognition or biometric categorisation, subject to detailed legal conditions
- Art. 50(4): Deployer labelling of deepfakes and AI-generated public-interest text; assess statutory exceptions
- Art. 50(5): Present notices clearly and distinguishably at first interaction/exposure; verify applicable scope

Transparency provisions generally apply from 2 August 2026. A limited transitional period may extend to 2 December 2026 for qualifying pre-market Article 50(2) providers; Legal must verify exact scope and dates.

## Source capture audit
| Source ID | Authority | Retrieval | SHA-256 |
| --- | --- | --- | --- |
| SRC-POLICY | internal-control | unverified | sha256:37a73ec1ecdb944f13454933a9c9d4ff09195665ffacef9fcb5fcb460e60bfc9 |
| SRC-SYSTEMS | operational-evidence | retrieved | sha256:5ccd555dac9dc3af5a77d3206105fb093565865f7283abe43f5339dd46ed8a80 |
| SRC-EVIDENCE | operational-evidence | retrieved | sha256:3dacdd595cbbdb17749bc879b01f197d2c5691ab5e2385aacef797ebdea7295b |
| SRC-CALENDAR | operational-evidence | retrieved | sha256:cb3e2ba90e96733e5713102f0653dd02d0282be92058e60febe5af899926d8ab |
| SRC-EURLEX | binding | retrieved | sha256:71f4bafaec77a0694b9950bd12432fd5ca271e5e15ae3f9fc27a2022fd0b5751 |
| SRC-GUIDANCE | advisory | retrieved | sha256:79e5f54a9cfd2d9ed7df23d2c7aaf8fafa03349a740e94db9d029ffb2e5f20b2 |

## System impact assessment
Each of AI-001 through AI-008 is **unresolved**, not compliant, non-compliant, or unaffected, until policy, exception and Legal interpretation have been reconciled against the captured company evidence.
For each system verify actual use, users, provider/deployer role, notice/disclosure state, synthetic content, known incidents, human-review path, exceptions and supporting evidence.
The system-specific row summaries below reflect real captured CSV rows without copying sensitive owner/contact or incident narratives.

| System | Provider role | Deployer role | Output | Notice | Human review | Evidence status | Incidents | Calendar items |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| AI-001 | no | yes | direct_interaction | yes | staff escalation | complete | 1 | 0 |
| AI-002 | no | yes | text | unknown | advisor approval | partial | 1 | 1 |
| AI-003 | no | yes | synthetic_image | visible_label | communications approval | complete | 1 | 1 |
| AI-004 | no | yes | direct_interaction | no | instructor escalation | complete | 1 | 1 |
| AI-005 | unknown | yes | classification | yes | human adjudication | stale | 2 | 1 |
| AI-006 | no | yes | text | not_applicable | author review | complete | 1 | 0 |
| AI-007 | no | yes | direct_interaction | no | marketing escalation | conflicting | 1 | 1 |
| AI-008 | no | yes | synthetic_audio_video | visible_label | communications approval | partial | 2 | 2 |

## Decisions, owner requests and propagation
Legal owns final statutory interpretation; Operations owns scheduling, activation and closure. All approvals are pending.
Changed system, policy, incident or calendar records must re-open the impact register, this brief and the draft calendar together.
Unknown due dates remain blank rather than invented. No notices sent.

## Unresolved source and authority blockers
- Verify source availability, fields and versions: SRC-POLICY
- Evidence/calendar references missing SYSTEMS ID ALL

## Draft-only limitations
No regulatory approval, incident closure, policy activation, notification, production-calendar write or vendor contact occurred.
Captured business data may be confidential and must not be committed to this public repository.
