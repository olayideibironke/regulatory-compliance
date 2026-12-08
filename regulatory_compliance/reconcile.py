"""Normalize captured Quillhaven spreadsheet records without exposing private row content.

Records are used only after their actual CSV headers and row IDs validate.
All rows retain a row number and content hash for traceability, while public
drafts exclude private owner/contact and incident narratives.
"""
import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

EXPECTED = {
    "SRC-SYSTEMS": ("system_id", "use_case", "provider_role", "deployer_role",
                    "exposed_group", "output_type", "current_notice",
                    "human_review", "evidence_status", "evidence_updated_at",
                    "record_version"),
    "SRC-EVIDENCE": ("record_id", "system_id", "record_type",
                     "reported_at", "status", "evidence_ref", "evidence_state"),
    "SRC-CALENDAR": ("action_id", "system_id", "action", "due_date",
                     "status", "approval_required", "source_version")
}
SAFE_SYSTEM_FIELDS = ("provider_role", "deployer_role", "output_type",
                      "current_notice", "human_review", "evidence_status",
                      "evidence_updated_at", "record_version")
SAFE_EVIDENCE_FIELDS = ("record_id", "record_type", "reported_at", "status", "evidence_state")
SAFE_CALENDAR_FIELDS = ("action_id", "due_date", "status", "approval_required", "source_version")


def _hash(row):
    raw = json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def read_rows(source, repo):
    source_id = source["id"]
    if source_id not in EXPECTED or source.get("retrieval_status") != "retrieved":
        return [], "Source has not been successfully captured as CSV"
    path_str = source.get("local_reference")
    if not path_str:
        return [], "Captured source has no local byte reference"
    repo = Path(repo).resolve()
    path = (repo / path_str).resolve()
    if not path.is_relative_to(repo) or not path.is_file():
        return [], "Captured source file unavailable or outside repository"
    content = path.read_bytes()
    if source.get("content_hash") != "sha256:" + hashlib.sha256(content).hexdigest():
        return [], "Captured source hash does not match file"
    try:
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        headers = set((reader.fieldnames or []))
        missing = set(EXPECTED[source_id]) - headers
        if missing:
            return [], "Missing required CSV headers: " + ", ".join(sorted(missing))
        output = []
        for line_no, raw in enumerate(reader, 2):
            if not any((value or "").strip() for value in raw.values() if isinstance(value, str)):
                continue
            if len(output) > 5000:
                return [], "Source unexpectedly exceeds 5000 rows"
            if None in raw:
                return [], "CSV row has more fields than header"
            row = {key: (value or "").strip() for key, value in raw.items()}
            output.append({
                "source_id": source_id,
                "line": line_no,
                "row_sha256": _hash(row),
                "system_id": row.get("system_id", ""),
                "fields": row
            })
        return output, None
    except (UnicodeDecodeError, csv.Error, ValueError):
        return [], "CSV encoding or structure is invalid"


def reconcile(sources, repo):
    """Create source-grounded **redacted** records; never infer compliance status."""
    by_id = {source["id"]: source for source in sources}
    all_rows = {}
    issues = []
    for source_id in EXPECTED:
        rows, error = read_rows(by_id.get(source_id, {}), repo) if source_id in by_id else ([], "No source")
        all_rows[source_id] = rows
        if error:
            issues.append({
                "id": "DATA-GAP-" + source_id, "summary": error,
                "evidence_ids": [source_id], "owner": "System owner",
                "rationale": "Do not assume the missing source information"
            })
    systems, evidence, calendar = (all_rows["SRC-SYSTEMS"],
                                  all_rows["SRC-EVIDENCE"], all_rows["SRC-CALENDAR"])
    seen = set()
    facts = []
    for row in systems:
        sid = row["system_id"]
        if not sid or sid in seen:
            issues.append({
                "id": "DATA-GAP-DUP-" + str(row["line"]),
                "summary": "Blank or duplicate AI system ID at SYSTEMS row " + str(row["line"]),
                "evidence_ids": ["SRC-SYSTEMS"], "owner": "System owner", "rationale": None
            })
            continue
        seen.add(sid)
        cleaned = {k: row["fields"].get(k) or "unknown" for k in SAFE_SYSTEM_FIELDS}
        facts.append({
            "id": "FACT-" + sid, "summary": "SYSTEMS record " + sid + " at row " + str(row["line"]),
            "evidence_ids": ["SRC-SYSTEMS"], "owner": "System owner",
            "rationale": "Descriptive record facts; not a legal interpretation",
            "row_locator": "row " + str(row["line"]),
            "row_sha256": row["row_sha256"], "system_id": sid, **cleaned
        })
    evidence_by_sid = defaultdict(list)
    for row in evidence:
        sid = row["system_id"]
        if not sid:
            issues.append({
                "id": "DATA-GAP-EVIDENCE-" + str(row["line"]),
                "summary": "Evidence record without system ID at row " + str(row["line"]),
                "evidence_ids": ["SRC-EVIDENCE"], "owner": "System owner", "rationale": None
            })
        evidence_by_sid[sid].append(row)
    evidence_records = []
    for sid, rows in evidence_by_sid.items():
        for row in rows:
            safe = {k: row["fields"].get(k) or "unknown" for k in SAFE_EVIDENCE_FIELDS}
            evidence_records.append({
                "id": "EV-" + str(row["line"]), "summary": "Recorded evidence state for " + (sid or "unknown system"),
                "evidence_ids": ["SRC-EVIDENCE"], "owner": "System owner",
                "rationale": "Recorded observation only; no incident marked closed here",
                "system_id": sid, "row_locator": "row " + str(row["line"]),
                "row_sha256": row["row_sha256"], **safe
            })
    calendar_by_sid = defaultdict(list)
    calendar_records = []
    for row in calendar:
        sid = row["system_id"]
        calendar_by_sid[sid].append(row)
        safe = {k: row["fields"].get(k) or "unknown" for k in SAFE_CALENDAR_FIELDS}
        calendar_records.append({
            "id": "CAL-" + str(row["line"]),
            "summary": "Existing calendar record for " + (sid or "unassigned system"),
            "evidence_ids": ["SRC-CALENDAR"], "owner": "Operations",
            "rationale": "Existing item; not newly scheduled",
            "row_locator": "row " + str(row["line"]),
            "row_sha256": row["row_sha256"], "system_id": sid, **safe
        })
    seen_sids = {f["system_id"] for f in facts}
    for sid in sorted(set(evidence_by_sid) | set(calendar_by_sid)):
        if sid and sid.upper() not in ("ALL", "GLOBAL", "MULTIPLE") and sid not in seen_sids:
            issues.append({
                "id": "DATA-GAP-ORPHAN-" + sid,
                "summary": "Evidence/calendar references missing SYSTEMS ID " + sid,
                "evidence_ids": ["SRC-SYSTEMS", "SRC-EVIDENCE", "SRC-CALENDAR"],
                "owner": "System owner", "rationale": "Owner must resolve linkage"
            })
    return {
        "system_facts": facts,
        "incident_evidence": evidence_records,
        "calendar_records": calendar_records,
        "issues": issues,
        "evidence_by_sid": {key: len(rows) for key, rows in evidence_by_sid.items()},
        "calendar_by_sid": {key: len(rows) for key, rows in calendar_by_sid.items()},
    }
