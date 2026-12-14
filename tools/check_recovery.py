#!/usr/bin/env python3
"""Check expected recovered deployment paths. By default fail if files are missing.
No network requests, no deployments, no external analytics."""
from pathlib import Path
import argparse, hashlib, json, sys
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--allow-incomplete", action="store_true", help="Read-only inventory mode; missing files do not fail validation")
p.add_argument("--verify-baseline", action="store_true", help="Verify saved snapshotted bytes; use only on an unmodified baseline")
args = p.parse_args()
root = Path(__file__).resolve().parents[1]
manifest = json.loads((root/"manifest.json").read_text(encoding="utf-8"))
missing, changed, errors, count = [], [], [], 0
for x in manifest["files"]:
    f = root/"site"/x["path"]
    if not f.is_file() or f.stat().st_size == 0:
        missing.append(x["path"])
        continue
    count += 1
    if args.verify_baseline and x["status"]=="saved":
        actual=hashlib.sha256(f.read_bytes()).hexdigest()
        if actual != x["sha256"] or f.stat().st_size != x["bytes"]:
            changed.append(x["path"])
    try:
        if f.suffix.lower() == ".html" and "</html>" not in f.read_text(encoding="utf-8").lower():
            errors.append(x["path"] + " (missing closing HTML tag)")
        if f.suffix.lower() == ".json":
            json.loads(f.read_text(encoding="utf-8"))
    except (UnicodeError,ValueError) as exc:
        errors.append(x["path"] + ": " + str(exc))
print(json.dumps({"expected": len(manifest["files"]), "present_nonempty": count, "missing": missing, "baseline_changed": changed, "format_errors":errors, "ready_for_further_staging_review":not (missing or changed or errors)}, ensure_ascii=False, indent=2))
sys.exit(1 if changed or errors or (missing and not args.allow_incomplete) else 0)
