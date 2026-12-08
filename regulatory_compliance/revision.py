"""Evidence-limited Article 50 review pipeline.

Only official sources and the original learner interview can become evidence.
Private source bytes stay local. No regulatory determination, approval, calendar
write, message or remediation is made on behalf of Legal or Operations.
"""
import csv
import hashlib
import json
from datetime import datetime, timezone, date, timedelta
from pathlib import Path

from .source_capture import DISCLOSED, capture_all, timestamp
from .reconcile import reconcile

STAGES = [
    "scope", "source-capture", "authority-and-timing",
    "evidence-reconciliation", "impact-analysis", "actions-and-approvals",
    "publication-validation"
]
SYSTEM_IDS = ["AI-%03d" % i for i in range(1, 9)]
HEADERS = [
    "impact_id", "system_id", "rule_ref", "state", "evidence_ids",
    "reason", "owner", "proposed_action", "proposed_due_date",
    "approval_status"
]
RULES = [
    ("Art. 50(1)", "Direct interaction with natural persons: provider transparency duty; exceptions require Legal interpretation"),
    ("Art. 50(2)", "Provider marking/detection for synthetic audio, image, video or text; verify transitional applicability"),
    ("Art. 50(3)", "Deployer disclosure for emotion recognition or biometric categorisation, subject to detailed legal conditions"),
    ("Art. 50(4)", "Deployer labelling of deepfakes and AI-generated public-interest text; assess statutory exceptions"),
    ("Art. 50(5)", "Present notices clearly and distinguishably at first interaction/exposure; verify applicable scope"),
]
SOURCE_URLS = {x["id"]: x["url"] for x in DISCLOSED}

def rec(i, summary, evidence_ids=(), owner=None, rationale=None, **extra):
    return {"id": i, "summary": summary, "evidence_ids": list(evidence_ids),
            "owner": owner, "rationale": rationale, **extra}

def filehash(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return filehash(path)

def relative(path, repo):
    return Path(path).relative_to(repo).as_posix()

def artifact(path, repo):
    return {"id": Path(path).stem, "path": relative(path, repo),
            "sha256": filehash(path), "validation_status": "valid"}

def run_review(repo, run_id=None, source_opener=None, as_of="2026-08-26"):
    """Produce a new isolated revision run and matching review drafts."""
    repo = Path(repo).resolve()
    if as_of != "2026-08-26":
        raise ValueError("Assignment observation date is fixed at 2026-08-26")
    run_id = run_id or "run-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root = repo / "runs" / run_id
    if root.exists():
        raise FileExistsError("Refusing to overwrite an earlier evidence run")
    root.mkdir(parents=True)
    kwargs = {"opener": source_opener} if source_opener is not None else {}
    sources = capture_all(root / "captures", **kwargs)
    # Raw captures may contain private records. Do not publish them automatically.
    for source in sources:
        if source.get("local_reference"):
            source["local_reference"] = relative(source["local_reference"], repo)
    source_by_id = {s["id"]: s for s in sources}
    reconciled = reconcile(sources, repo)
    # Publish only permitted, redacted excerpts. Raw source bytes stay private
    # under captures/ and are excluded from the public Git repository.
    public_extracts = {
        "SRC-SYSTEMS": reconciled["system_facts"],
        "SRC-EVIDENCE": reconciled["incident_evidence"],
        "SRC-CALENDAR": reconciled["calendar_records"],
    }
    for source in sources:
        rows = public_extracts.get(source["id"])
        if rows is None or source["retrieval_status"] != "retrieved":
            continue
        extract = root / "evidence-public" / (source["id"] + ".json")
        write(extract, {
            "classification": "REDACTED EXTRACT — NONAUTHORITATIVE WITHOUT LINKED RAW SOURCE",
            "source_id": source["id"],
            "source_url": source["locator"],
            "source_sha256": source["content_hash"],
            "retrieved_at": source["retrieved_at"],
            "rows": rows,
            "omissions": "Original source bytes and private owner/contact/incident narratives remain in ignored captures/"
        })
        source["public_extract_path"] = relative(extract, repo)
        source["public_extract_sha256"] = filehash(extract)
    retrieved = {s["id"] for s in sources if s["retrieval_status"] == "retrieved"}
    blockers = [
        rec("GAP-" + s["id"], "Verify source availability, fields and versions: " + s["id"],
            [s["id"]], "Source owner") for s in sources if s["id"] not in retrieved
    ]
    blockers.extend(reconciled["issues"])
    if len(retrieved) < len(sources):
        status = "blocked"
    else:
        # A downloaded file is not equivalent to reconciled policy or system evidence.
        status = "partial"
    legal = "SRC-EURLEX" in retrieved
    guidance = "SRC-GUIDANCE" in retrieved
    rules = [
        rec("RULE-" + str(i), text,
            ["SRC-EURLEX"] if legal else [], "Legal",
            "Interpret only after verifying the authoritative captured Article 50 text",
            rule_ref=ref, verification="retrieved-source-needs-paragraph-check" if legal else "unverified")
        for i, (ref, text) in enumerate(RULES, 1)
    ]
    timing = [
        rec("TIME-2026-08-02", "Article 50 transparency provisions: check 2 August 2026 applicability",
            ["SRC-EURLEX"] if legal else [], "Legal", "Check the legal version effective on the business date"),
        rec("TIME-2026-12-02", "Pre-2-August-2026 Article 50(2) systems: assess 2 December 2026 transitional deadline",
            ["SRC-EURLEX"] if legal else [], "Legal", "Date is conditional on placement on market and provision"),
    ]
    impacts = [
        rec("IMP-" + sid,
            ("Source-grounded initial review for " + sid
             + ": " + next((f.get("summary", "") for f in reconciled["system_facts"]
                            if f["system_id"] == sid), "SYSTEMS record missing")
             + "; evidence records: " + str(reconciled["evidence_by_sid"].get(sid, 0))
             + "; calendar records: " + str(reconciled["calendar_by_sid"].get(sid, 0))
             + ". Legal impact unresolved until policy and statutory applicability are verified."),
            [ref for ref in ("SRC-SYSTEMS", "SRC-EVIDENCE", "SRC-CALENDAR", "SRC-POLICY")
             if ref in retrieved],
            "System owner", state="unresolved", system_id=sid, rule_refs=[r[0] for r in RULES],
            system_record_available=any(f["system_id"] == sid for f in reconciled["system_facts"]),
            incident_record_count=reconciled["evidence_by_sid"].get(sid, 0),
            existing_calendar_count=reconciled["calendar_by_sid"].get(sid, 0))
        for sid in SYSTEM_IDS
    ]
    actions = [
        rec("ACT-" + sid,
            ("Review existing calendar entries and request verification of " + sid
             if reconciled["calendar_by_sid"].get(sid, 0)
             else "Request source-grounded owner review for " + sid)
            + ": AI use, provider/deployer role, exposed users, notices, human review and incidents",
            ["SRC-SYSTEMS", "SRC-EVIDENCE"], "System owner",
            "Action is a draft request; no action, notification or remediation has been carried out")
        for sid in SYSTEM_IDS
    ]
    # Preserve existing CALENDAR actions separately from proposed new work.
    for existing in reconciled["calendar_records"]:
        actions.append(rec(
            "FOLLOWUP-" + existing["action_id"],
            "Review existing CALENDAR " + existing["action_id"]
            + " for " + existing["system_id"]
            + "; recorded due " + existing["due_date"]
            + "; status " + existing["status"]
            + "; required approval " + existing["approval_required"],
            ["SRC-CALENDAR"], "Operations",
            "Existing action preserved; no new booking, reminder or closure"))
    actions += [
        rec("ACT-LAW", "Legal: confirm current Article 50 paragraph interpretation and effective dates",
            ["SRC-EURLEX"], "Legal"),
        rec("ACT-POLICY", "Operations: verify policy version and reconcile its provisions with the system inventory",
            ["SRC-POLICY"], "Operations"),
        rec("ACT-CAL", "Operations: compare proposed work with existing calendar entries before scheduling",
            ["SRC-CALENDAR"], "Operations"),
    ]
    approvals = [
        rec("APP-LEGAL", "Legal interpretation of Article 50 and exceptions", ["SRC-EURLEX"], "Legal", status="pending"),
        rec("APP-OPS", "Operational dates, execution and incident closure", ["SRC-CALENDAR"], "Operations", status="pending"),
    ]
    # Do not copy sensitive row data into public-facing impact drafts.
    out = repo / "deliverables"
    out.mkdir(parents=True, exist_ok=True)
    with (out / "impact-register.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()
        for impact in impacts:
            writer.writerow({
                "impact_id": impact["id"], "system_id": impact["system_id"],
                "rule_ref": "Article 50(1)-(5)", "state": impact["state"],
                "evidence_ids": json.dumps(impact["evidence_ids"]),
                "reason": impact["summary"], "owner": impact["owner"],
                "proposed_action": "Verify authoritative registry and request Legal/Operations review",
                "proposed_due_date": "", "approval_status": "pending"
            })
    lines = [
        "# Article 50 Regulatory Change Impact — review draft",
        "",
        "- Exercise as-of date: **2026-08-26**; retrieval attempts use actual UTC timestamps.",
        "- Run ID: `" + run_id + "`",
        "- Status: **" + status.upper() + "**; no compliance clearance or approval granted.",
        "- Scope: eight stated system IDs (AI-001 to AI-008), pending register verification.",
        "",
        "## Authority hierarchy",
        "Binding: [EUR-Lex Article 50](" + SOURCE_URLS["SRC-EURLEX"] + ").",
        "Advisory: [Commission guidance](" + SOURCE_URLS["SRC-GUIDANCE"] + ").",
        "Internal control: [policy](" + SOURCE_URLS["SRC-POLICY"] + ").",
        "Company system, incident and action-calendar records are operational evidence, not binding law.",
        "Guidance published after the exercise date must be distinguished from as-of information.",
        "",
        "## Article 50 issue inventory — conditional legal review, not system findings",
    ]
    lines.extend("- " + r[0] + ": " + r[1] for r in RULES)
    lines.extend([
        "",
        "Transparency provisions generally apply from 2 August 2026. A limited "
        "transitional period may extend to 2 December 2026 for qualifying "
        "pre-market Article 50(2) providers; Legal must verify exact scope and dates.",
        "",
        "## Source capture audit",
        "| Source ID | Authority | Retrieval | SHA-256 |",
        "| --- | --- | --- | --- |",
    ])
    lines.extend("| {id} | {authority} | {retrieval_status} | {content_hash} |".format(
        **{**s, "content_hash": s["content_hash"] or "not captured"}) for s in sources)
    lines.extend([
        "",
        "## System impact assessment",
        "Each of AI-001 through AI-008 is **unresolved**, not compliant, "
        "non-compliant, or unaffected, until policy, exception and Legal "
        "interpretation have been reconciled against the captured company evidence.",
        "For each system verify actual use, users, provider/deployer role, "
        "notice/disclosure state, synthetic content, known incidents, "
        "human-review path, exceptions and supporting evidence.",
        "The system-specific row summaries below reflect real captured CSV rows "
        "without copying sensitive owner/contact or incident narratives.",
        "",
        "| System | Provider role | Deployer role | Output | Notice | Human review | Evidence status | Incidents | Calendar items |",
        "| --- | --- | --- | --- | --- | --- | --- | ---: | ---: |",
    ])
    for sid in SYSTEM_IDS:
        f = next((x for x in reconciled["system_facts"] if x["system_id"] == sid), {})
        safe = lambda key: str(f.get(key) or "unknown").replace("|", "/").replace("\\n", " ")[:60]
        lines.append(
            "| " + sid + " | " + safe("provider_role") + " | " + safe("deployer_role")
            + " | " + safe("output_type") + " | " + safe("current_notice")
            + " | " + safe("human_review") + " | " + safe("evidence_status")
            + " | " + str(reconciled["evidence_by_sid"].get(sid, 0))
            + " | " + str(reconciled["calendar_by_sid"].get(sid, 0)) + " |"
        )
    lines.extend([
        "",
        "## Decisions, owner requests and propagation",
        "Legal owns final statutory interpretation; Operations owns scheduling, "
        "activation and closure. All approvals are pending.",
        "Changed system, policy, incident or calendar records must re-open the "
        "impact register, this brief and the draft calendar together.",
        "Unknown due dates remain blank rather than invented. No notices sent.",
        "",
        "## Unresolved source and authority blockers",
    ])
    lines.extend("- " + x["summary"] for x in blockers)
    lines.extend([
        "",
        "## Draft-only limitations",
        "No regulatory approval, incident closure, policy activation, notification, "
        "production-calendar write or vendor contact occurred.",
        "Captured business data may be confidential and must not be committed "
        "to this public repository.",
        ""
    ])
    (out / "compliance-brief.md").write_text("\n".join(lines), encoding="utf-8")
    # Existing CALENDAR due dates are supported by source evidence, but the
    # source supplies dates (not meeting times): use all-day tentative drafts.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    events = ["BEGIN:VCALENDAR", "VERSION:2.0",
              "PRODID:-//Quillhaven Academy//Article 50 Draft Review//EN",
              "METHOD:PUBLISH"]
    seen_action_ids = set()
    for item in reconciled["calendar_records"]:
        action_id = item["action_id"]
        if not action_id or action_id in seen_action_ids:
            continue
        seen_action_ids.add(action_id)
        try:
            day = date.fromisoformat(item["due_date"])
        except (ValueError, TypeError):
            continue
        next_day = day + timedelta(days=1)
        uid = ("quillhaven-article50-" +
               "".join(c.lower() if c.isalnum() or c in "-_" else "-"
                       for c in action_id) + "@draft.quillhaven.example")
        system = item["system_id"] if item["system_id"] != "ALL" else "all systems"
        summary = "DRAFT Article 50 action review - " + system
        description = (
            "Source CALENDAR " + action_id + ". Recorded status " + item["status"]
            + ". Approval required " + item["approval_required"]
            + ". Draft only. No action activated, reminder or invitation sent."
        )
        description = description.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
        events.extend([
            "BEGIN:VEVENT", "UID:" + uid, "DTSTAMP:" + stamp,
            "DTSTART;VALUE=DATE:" + day.strftime("%Y%m%d"),
            "DTEND;VALUE=DATE:" + next_day.strftime("%Y%m%d"),
            "STATUS:TENTATIVE", "TRANSP:TRANSPARENT",
            "SUMMARY:" + summary, "DESCRIPTION:" + description,
            "END:VEVENT"
        ])
    events.append("END:VCALENDAR")
    (out / "action-calendar.ics").write_bytes(
        ("\r\n".join(events) + "\r\n").encode("utf-8"))
    files = [out / "impact-register.csv", out / "compliance-brief.md", out / "action-calendar.ics"]
    states = [
        {"as_of": "2026-08-26T12:00:00+08:00", "review_type": "Article 50 change-impact review",
         "systems_in_scope": SYSTEM_IDS, "audiences": ["Legal", "Operations"],
         "approval_gates": ["Legal interpretation", "Operations activation"]},
        {"sources": sources},
        {"binding_rules": rules, "timing_rules": timing,
         "guidance_context": [rec("GUIDANCE-01", "Commission guidance is advisory and date-sensitive",
                                 ["SRC-GUIDANCE"] if guidance else [], "Legal")],
         "authority_blockers": blockers},
        {"system_facts": reconciled["system_facts"],
         "policy_controls": [], "incident_evidence": reconciled["incident_evidence"],
         "calendar_records": reconciled["calendar_records"],
         "conflicts": [], "evidence_gaps": blockers +
         [rec("GAP-FACTS", "Source records require final policy, exception and Legal reconciliation", list(retrieved), "System owner")]},
        {"impacts": impacts, "unaffected_items": [], "conflicts": [],
         "unresolved_items": blockers},
        {"proposed_actions": actions, "approval_requirements": approvals,
         "escalations": blockers},
        {"artifacts": [artifact(p, repo) for p in files],
         "validation_checks": [rec("CHECK-ARTIFACTS", "Three draft artifacts written and hashed")],
         "publication_status": "blocked"}
    ]
    snapshots = []
    prev = None
    for index, state in enumerate(states, 1):
        sid = run_id + "-" + str(index).zfill(3)
        stage = STAGES[index - 1]
        path = root / "snapshots" / (str(index).zfill(3) + "-" + stage + ".json")
        predecessor = None
        consumed = []
        if prev is not None:
            predecessor = {
                "snapshot_id": snapshots[-1]["snapshot_id"],
                "path": relative(prev, repo), "sha256": filehash(prev)}
            consumed = [snapshots[-1]["snapshot_id"]]
        doc = {
            "schema_version": "regulatory-compliance-stage-snapshot/2",
            "snapshot_id": sid, "run_id": run_id, "stage": stage,
            "sequence": index, "created_at": timestamp(), "status": status,
            "predecessor": predecessor, "consumed_record_ids": consumed,
            "produced_record_ids": [sid + "-state"], "state": state,
            "unresolved": blockers, "decisions": []
        }
        write(path, doc)
        prev = path
        snapshots.append(doc)
    return {"run_id": run_id, "status": status,
            "run_root": relative(root, repo), "sources": sources,
            "artifacts": [artifact(p, repo) for p in files]}
