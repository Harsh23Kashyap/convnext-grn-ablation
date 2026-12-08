"""Check an exported case file against the published data.json. Exit 0 when it matches, 1 otherwise.

Usage: python3 website/tools/check_export.py <case.json> [<data.json>]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
CASE_KEYS = ("file", "target", "pred_on", "pred_off", "cos_on_blocks", "cos_off_blocks", "grn_in_out")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    export = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("package_version", "data_sha256", "run_sha256"):
        if export.get(key) != data.get(key):
            problems.append(f"{key} differs from data.json")
    if export.get("kind") != "grn-case" or export.get("view") not in ("ablation", "mechanism"):
        problems.append("not a case export")
    claim_ids = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= claim_ids:
        problems.append("claim ids missing or not in data.json")
    case = export.get("case") or {}
    match = next((c for c in data["cases"] if c["file"] == case.get("file")), None)
    if match is None:
        problems.append("case file not in the published cohort")
    else:
        for k in CASE_KEYS:
            if case.get(k) != match[k]:
                problems.append(f"case field {k} differs from data.json")
        if export.get("class_name") != data["classes"].get(match["file"].split("/")[0]):
            problems.append("class name differs")
        for key, src in (("mean_on", "cos_on_blocks"), ("mean_off", "cos_off_blocks")):
            if abs(export.get(key, -1) - sum(match[src]) / len(match[src])) > 1e-12:
                problems.append(f"{key} does not equal the mean of {src}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", case.get("file", ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
