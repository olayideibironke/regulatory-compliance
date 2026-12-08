"""Read only the source URLs disclosed in the learner's original interview.

Network failures and login pages are evidence gaps, never successful retrievals.
Captured bytes are immutable, SHA-256 hashed and kept outside source code.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, urlunsplit

DISCLOSED = [
    {"id": "SRC-POLICY", "role": "internal-policy", "authority": "internal-control",
     "url": "https://private-pecorino-70e.notion.site/Project-2-Regulatory-Compliance-Current-Internal-Policies-3ba0b700541e81f09998d48f3b1c2856"},
    {"id": "SRC-SYSTEMS", "role": "operational-record", "authority": "operational-evidence",
     "url": "https://docs.google.com/spreadsheets/d/10ky745H_1h9XbGCXPJsiRp5yfdeU08TZtmrsCMinGgU/export?format=csv"},
    {"id": "SRC-EVIDENCE", "role": "operational-record", "authority": "operational-evidence",
     "url": "https://docs.google.com/spreadsheets/d/19BYZ68OSbsa1i9OfF6MzthrdC6q6mt6IWk6ucI8u7Rk/export?format=csv"},
    {"id": "SRC-CALENDAR", "role": "operational-record", "authority": "operational-evidence",
     "url": "https://docs.google.com/spreadsheets/d/1xtXl_P7Yb9LaECZjjgtlyI-idoAJTAhH-1gQ4vQaCGA/export?format=csv"},
    {"id": "SRC-EURLEX", "role": "binding-regulation", "authority": "binding",
     "url": "https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng"},
    {"id": "SRC-GUIDANCE", "role": "official-guidance", "authority": "advisory",
     "url": "https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act"},
]

def timestamp():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()

def record(source, root, opener=urlopen):
    """Retrieve bytes once; do not infer content from HTTP 200 alone."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    result = {
        "id": source["id"], "summary": "Attempted disclosed source retrieval",
        "evidence_ids": [], "owner": None, "rationale": None,
        "source_role": source["role"], "authority": source["authority"],
        "locator": source["url"], "retrieved_at": timestamp(),
        "retrieval_status": "unavailable", "content_type": "unknown",
        "version_metadata": None, "content_hash": None, "local_reference": None,
    }
    try:
        req = Request(source["url"], headers={
            "User-Agent": "Quillhaven-AI-Article50-Evidence-Review/1.0",
            "Accept": "text/html,text/plain,text/csv,application/pdf,*/*",
        })
        with opener(req, timeout=16) as response:
            data = response.read(8 * 1024 * 1024 + 1)
            media = response.headers.get("Content-Type", "application/octet-stream")
            final_url = response.geturl()
            meta = {
                "etag": response.headers.get("ETag"),
                "last_modified": response.headers.get("Last-Modified"),
                "http_status": response.getcode(),
                "final_url": urlunsplit((*urlsplit(final_url)[:3], "", "")),
            }
        result["retrieved_at"] = timestamp()
        result["content_type"] = media
        result["version_metadata"] = meta
        if len(data) > 8 * 1024 * 1024:
            result.update(retrieval_status="invalid", summary="Source exceeds 8MB capture limit")
            return result
        trimmed = data[:4096].lower()
        html = b"text/html" in media.lower().encode()
        csv_expected = "/export?format=csv" in source["url"]
        if not data.strip():
            result.update(retrieval_status="invalid", summary="Empty response; not source evidence")
            return result
        if any(token in trimmed for token in (b"sign in to", b"accounts.google.com", b"enable javascript to", b"permission denied")):
            result.update(retrieval_status="unverified", summary="Authentication/interstitial content, not authoritative records")
            return result
        if csv_expected and (html or b"<html" in trimmed or b"<!doctype html" in trimmed):
            result.update(retrieval_status="unverified", summary="Spreadsheet export returned HTML instead of CSV")
            return result
        if csv_expected and b"," not in data[:4096] and b";" not in data[:4096]:
            result.update(retrieval_status="unverified", summary="Spreadsheet export has no verifiable tabular delimiter")
            return result
        ext = ".csv" if csv_expected else ".html" if html else ".bin"
        dest = root / (source["id"] + "-" + hashlib.sha256(data).hexdigest()[:16] + ext)
        dest.write_bytes(data)
        if source["id"] == "SRC-POLICY" and not any(
                marker in data.lower() for marker in (b"ai-pol-2026", b"policy_version", b"disclosure rules", b"article 50")):
            result.update(
                retrieval_status="unverified",
                summary="Notion HTML captured but recognizable policy body/version not visible",
                content_hash=digest(data), local_reference=str(dest))
        else:
            result.update(retrieval_status="retrieved",
                          summary="Captured response bytes (claims require field-level verification)",
                          content_hash=digest(data), local_reference=str(dest))
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
        result.update(summary="Retrieval unavailable: " + type(error).__name__,
                      version_metadata={"error_type": type(error).__name__})
    return result

def capture_all(root, sources=DISCLOSED, opener=urlopen):
    return [record(s, root, opener=opener) for s in sources]
