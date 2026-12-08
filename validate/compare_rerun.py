"""Compare results/rerun-1 against results/extension-run-1 by the PROTOCOL.md rerun tolerance rules."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ABS_TOL = 1e-6
EXACT = ("file", "target", "pred_on", "pred_off")
FLOATS = ("cos_on_blocks", "cos_off_blocks", "grn_in_out")


def flat(x):
    if isinstance(x, list):
        return [v for item in x for v in flat(item)]
    return [x]


def main():
    a = json.load(open(os.path.join(PKG, "results/extension-run-1/results.json")))
    b = json.load(open(os.path.join(PKG, "results/rerun-1/results.json")))
    diffs, max_abs = [], 0.0
    if len(a["rows"]) != len(b["rows"]):
        diffs.append(f"row count {len(a['rows'])} vs {len(b['rows'])}")
    for i, (ra, rb) in enumerate(zip(a["rows"], b["rows"])):
        for k in EXACT:
            if ra[k] != rb[k]:
                diffs.append(f"rows[{i}].{k}: {ra[k]} vs {rb[k]}")
        for k in FLOATS:
            fa, fb = flat(ra[k]), flat(rb[k])
            if len(fa) != len(fb):
                diffs.append(f"rows[{i}].{k}: length {len(fa)} vs {len(fb)}")
                continue
            for j, (x, y) in enumerate(zip(fa, fb)):
                d = abs(x - y)
                max_abs = max(max_abs, d)
                if d > ABS_TOL:
                    diffs.append(f"rows[{i}].{k}[{j}]: {x} vs {y}")
    sa, sb = a["summary"], b["summary"]
    for key in ("primary_cos_on_minus_off", "mechanism_grn_out_minus_in"):
        for x, y in zip([sa[key]["mean"], sa[key]["sd"]] + sa[key]["ci95"], [sb[key]["mean"], sb[key]["sd"]] + sb[key]["ci95"]):
            max_abs = max(max_abs, abs(x - y))
            if abs(x - y) > ABS_TOL:
                diffs.append(f"summary.{key}: {x} vs {y}")
    for k in ("on_only", "off_only", "discordant", "acc_on", "acc_off"):
        if sa["top1"][k] != sb["top1"][k]:
            diffs.append(f"summary.top1.{k}: {sa['top1'][k]} vs {sb['top1'][k]}")
    if sa["outcome"] != sb["outcome"]:
        diffs.append(f"summary.outcome: {sa['outcome']} vs {sb['outcome']}")
    if sa["cohort"] != sb["cohort"]:
        diffs.append("summary.cohort differs")
    print(json.dumps({"matched": not diffs, "differences": diffs[:50], "n_differences": len(diffs),
                      "max_abs_float_difference": max_abs, "rows_compared": min(len(a["rows"]), len(b["rows"])),
                      "outcome_original": sa["outcome"], "outcome_rerun": sb["outcome"]}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
