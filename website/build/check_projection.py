"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    run_path = os.path.join(PKG, data["run_file"])
    if hashlib.sha256(open(run_path, "rb").read()).hexdigest() != data["run_sha256"]:
        problems.append("run file hash differs")
    rows = json.load(open(run_path))["rows"]
    if len(rows) != len(data["cases"]):
        problems.append("case count differs")
    for r, case in zip(rows, data["cases"]):
        for k, v in case.items():
            if r.get(k) != v:
                problems.append(f"case {case.get('file')} field {k} differs")
        if case["file"].split("/")[0] not in data["classes"]:
            problems.append(f"case {case['file']} has no class name")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
