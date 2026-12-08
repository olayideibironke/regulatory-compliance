"""Privacy-preserving audit of retrieved source file structure.

Only CSV header names and row counts are printed: never spreadsheet row values,
personal names, medical or incident details. Authentication pages are not data.
"""
import csv
import json
from pathlib import Path


def inspect_run(run_root, repository_root):
    run_root = Path(run_root).resolve()
    repository_root = Path(repository_root).resolve()
    stage2 = json.loads(
        (run_root / "snapshots/002-source-capture.json").read_text(encoding="utf-8")
    )
    output = []
    for record in stage2["state"]["sources"]:
        item = {
            "id": record["id"],
            "status": record["retrieval_status"],
            "content_type": record["content_type"],
            "source_size_bytes": None,
            "headers": None,
            "row_count": None,
            "content_checks": [],
        }
        ref = record.get("local_reference")
        if ref:
            path = (repository_root / ref).resolve()
            if not path.is_relative_to(repository_root) or not path.is_file():
                item["content_checks"].append("missing-or-unsafe-source-file")
            else:
                raw = path.read_bytes()
                item["source_size_bytes"] = len(raw)
                if record["id"] in ("SRC-SYSTEMS", "SRC-EVIDENCE", "SRC-CALENDAR"):
                    try:
                        content = raw.decode("utf-8-sig")
                        rows = csv.reader(content.splitlines())
                        header = next(rows, [])
                        # Only structural column names, not underlying values.
                        item["headers"] = [h.strip()[:70] for h in header[:75]]
                        item["row_count"] = sum(1 for r in rows if any(x.strip() for x in r))
                        if item["row_count"] == 0:
                            item["content_checks"].append("no-data-rows")
                        if any(x.lower().startswith("<!doctype") for x in header):
                            item["content_checks"].append("html-not-csv")
                    except (UnicodeDecodeError, csv.Error):
                        item["content_checks"].append("unreadable-csv")
                else:
                    lower = raw[:250000].lower()
                    item["content_checks"].append(
                        "keyword-article-50-detected" if b"article 50" in lower or b"article%2050" in lower
                        else "no-article-50-keyword-in-first-250kb"
                    )
                    if record["id"] == "SRC-POLICY" and b"ai-pol" not in lower:
                        item["content_checks"].append("specific-policy-version-not-visible")
        output.append(item)
    return output


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--run-root", required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    print(json.dumps(inspect_run(a.run_root, root), indent=2))
