# Article 50 Regulatory Change Impact — review draft

- Exercise as-of date: **2026-08-26**; retrieval attempts use actual UTC timestamps.
- Run ID: `run-20261208T002657360489Z`
- Status: **BLOCKED**; no compliance clearance or approval granted.
- Scope: eight stated system IDs (AI-001 to AI-008), pending register verification.

## Authority hierarchy
Binding: [EUR-Lex Article 50](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng).
Advisory: [Commission guidance](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act).
Internal control: [policy](https://private-pecorino-70e.notion.site/Project-2-Regulatory-Compliance-Current-Internal-Policies-3ba0b700541e81f09998d48f3b1c2856).
Company system, incident and action-calendar records are operational evidence, not binding law.
Policy text and September 12 retrospective context were supplied by the learner, not successfully retrieved from the disclosed Notion policy page; original Notion retrieval status is preserved.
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
| SRC-EURLEX | binding | retrieved | sha256:5d8382e9df6e7fd63fe60e473a5bccfe239673f41e2bfa1174240e5bfda1e7ec |
| SRC-GUIDANCE | advisory | retrieved | sha256:79e5f54a9cfd2d9ed7df23d2c7aaf8fafa03349a740e94db9d029ffb2e5f20b2 |
| USR-POLICY-2026-08-15 | internal-control | unverified | sha256:a66bccaad204ed570bd2bbd9370565bf236561f7f010642196ac48bc5fd89d91 |
| USR-CONTEXT-2026-09-12-R1 | operational-evidence | unverified | sha256:a66bccaad204ed570bd2bbd9370565bf236561f7f010642196ac48bc5fd89d91 |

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

## Retrospective policy-and-context impact assessment
The internal copy is AI-POL-2026-08-15. Context RC-CONTEXT-2026-09-12-R1 was authored September 12 and describes the August 26 operating scenario; it must not be passed off as contemporaneous August 26 proof.
Quillhaven's Dublin EU programme deployment and the distinct provider/deployer roles matter. AI-001/002/003/004/006/007/008 are described as licensed third-party products; AI-005's current-release provider role is unresolved.
The June 1, 2026 supplier market-entry dates for AI-003 and AI-008 require attention to the conditional Article 50(2) transitional deadline of December 2, 2026, rather than inventing a Quillhaven provider duty.

| System | Rule or control | Preliminary state | Evidence-grounded issue |
| --- | --- | --- | --- |
| AI-001 | Art. 50(1) | unresolved | Direct interaction identified, but Quillhaven is reported as a deployer rather than statutory provider; supplier disclosure obligation and contextual obviousness require Legal review. |
| AI-001 | Policy/DirectInteraction | unresolved | Recorded notice appears present; verify that it was provided at or before first interaction. |
| AI-002 | Art. 50(1) | supported-no-impact | Private staff drafting does not expose applicants to a direct AI conversation on supplied operating facts; scope-specific conclusion only. |
| AI-002 | Art. 50(4) | supported-no-impact | Human-edited individual applicant correspondence is not content published to inform the public about public-interest matters, on supplied facts. |
| AI-003 | Art. 50(2) | unresolved | Synthetic images are generated by a third-party supplier. Provider marking duty and June 2026 market-entry transition require supplier proof; Quillhaven provider role not established. |
| AI-003 | Art. 50(4) | supported-no-impact | Clearly fictional illustrated scenes are not presented as recordings or photographs of authentic existing persons/places/events on supplied facts; deepfake definition not established. |
| AI-003 | Policy/Provenance | conflicting | REC-003 published-copy metadata conflict blocks confirmation that machine-readable provenance survived publication; Communications visible-label controls remain separately reviewed. |
| AI-004 | Art. 50(1) | unresolved | Learners directly use licensed pronunciation AI; provider's notice obligations and exceptions require Legal review of roles. |
| AI-004 | Policy/DirectInteraction | supported-impact | Internal first-interaction notice requirement is triggered, and existing records report no notice; plan owner correction, without calling this a final legal violation. |
| AI-005 | Art. 50(3) | unresolved | Assessment flags may or may not depend on biometric emotion/intent inference or categorisation; human adjudication does not resolve this. |
| AI-005 | Art. 50(1)-(2) | unresolved | Current provider/release/market-entry documentation is missing; no provider or transitional status can be determined. |
| AI-005 | Policy/Evidence | supported-impact | Stale current-release evidence requires a refreshed owner record before clearance. |
| AI-006 | Art. 50(1) | supported-no-impact | Private staff-only summary tool entails no direct learner/applicant/public AI interaction on supplied facts. |
| AI-006 | Art. 50(4) | supported-no-impact | No public-interest publication, deepfake image/audio/video, or outward distribution on supplied facts. |
| AI-007 | Art. 50(1) | unresolved | Visitors engage in direct AI conversation, but an obviously fictional guide graphic alone does not establish that the AI nature is obvious. |
| AI-007 | Policy/DirectInteraction | conflicting | REC-008 captures and owner/banner claims conflict. Request actual first-interaction proof before policy disclosure finding. |
| AI-008 | Art. 50(2) | unresolved | Third-party video/audio provider marking duty must be verified with provider; June 2026 market-entry is not Quillhaven provider evidence. |
| AI-008 | Art. 50(4) | supported-impact | Manipulated actual-presenter speech/lip movements could be mistaken for authentic footage and require deployer deepfake disclosure review, subject to Legal interpretation; creative exception not supported by supplied facts. |
| AI-008 | Policy/Provenance | conflicting | Recorded visible-label account and untested provenance leave disclosure evidence unresolved; no exception has Legal approval or recorded expiry. |

Policy first-interaction disclosure, provenance, stale/conflicting evidence and exception approvals remain distinct controls; a review finding does not establish a legal violation or grant a statutory exemption.

## Decisions, owner requests and propagation
Legal owns final statutory interpretation; Operations owns scheduling, activation and closure. All approvals are pending.
Changed system, policy, incident or calendar records must re-open the impact register, this brief and the draft calendar together.
Unknown due dates remain blank rather than invented. No notices sent.

## Unresolved source and authority blockers
- Verify source availability, fields and versions: SRC-POLICY
- Verify source availability, fields and versions: USR-POLICY-2026-08-15
- Verify source availability, fields and versions: USR-CONTEXT-2026-09-12-R1

## Draft-only limitations
No regulatory approval, incident closure, policy activation, notification, production-calendar write or vendor contact occurred.
Captured business data may be confidential and must not be committed to this public repository.
