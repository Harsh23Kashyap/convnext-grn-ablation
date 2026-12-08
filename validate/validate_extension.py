"""Separately implemented validation of results/extension-run-1 from raw rows, PROTOCOL.md and the paper's metric.

Run with the package venv: environment/.venv/bin/python validate/validate_extension.py [results_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAL_DIR = "../../cache/datasets/imagenette2-320/imagenette2-320/val"
WEIGHTS_SHA256 = "6389c2f5a427b01a922e66e6d352c707424cccb62390c6936bc612e3d10b7ebb"
WEIGHTS_GLOB_ROOT = "../../cache/models/hf/models--timm--convnextv2_atto.fcmae_ft_in1k"
WEIGHTS_REV = "2de59190576d00653aabde4bcd4af7525a93ad1b"
# ImageNet-1K indices of the 10 Imagenette synsets (standard sorted-synset order of ILSVRC2012).
IMAGENET_INDEX = {"n01440764": 0, "n02102040": 217, "n02979186": 482, "n03000684": 491, "n03028079": 497,
                  "n03394916": 566, "n03417042": 569, "n03425413": 571, "n03445777": 574, "n03888257": 701}
COHORT_START, PER_CLASS, BLOCKS = 5, 5, 12
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def expected_cohort():
    out = []
    for wnid in sorted(d for d in os.listdir(VAL_DIR) if d.startswith("n")):
        files = sorted(f for f in os.listdir(os.path.join(VAL_DIR, wnid)) if f.lower().endswith(".jpeg"))
        out += [f"{wnid}/{f}" for f in files[COHORT_START:COHORT_START + PER_CLASS]]
    return out


def mean(xs):
    return sum(xs) / len(xs)


def t_interval(d):
    n = len(d)
    m = mean(d)
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": m, "sd": sd, "ci95": [m - half, m + half]}


def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def label(ci, drop_points):
    lo, hi = ci
    if lo >= 0.02 and drop_points >= 2:
        return "H1 diversity"
    inside = lo >= -0.01 and hi <= 0.01
    if inside and drop_points >= 2:
        return "H0 scale only"
    if inside and abs(drop_points) < 2:
        return "H2 redundant"
    return "inconclusive"


def close(a, b, tol=TOL):
    return abs(a - b) <= tol


def recompute(rows):
    prim = [mean(r["cos_on_blocks"]) - mean(r["cos_off_blocks"]) for r in rows]
    mech = [mean([o - i for i, o in r["grn_in_out"]]) for r in rows]
    on_ok = [r["pred_on"] == r["target"] for r in rows]
    off_ok = [r["pred_off"] == r["target"] for r in rows]
    b = sum(1 for a, z in zip(on_ok, off_ok) if a and not z)
    c = sum(1 for a, z in zip(on_ok, off_ok) if z and not a)
    p_ci = t_interval(prim)
    acc_on, acc_off = sum(on_ok) / len(rows), sum(off_ok) / len(rows)
    return {"primary_cos_on_minus_off": p_ci, "mechanism_grn_out_minus_in": t_interval(mech),
            "top1": {"on_only": b, "off_only": c, "discordant": b + c, "p_two_sided": exact_mcnemar(b, c),
                     "acc_on": acc_on, "acc_off": acc_off, "correct_on": sum(on_ok), "correct_off": sum(off_ok)},
            "outcome": label(p_ci["ci95"], 100 * (acc_on - acc_off))}


def check(data, cohort):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows, summ = data["rows"], data["summary"]
    add("row count is 50", len(rows) == 50, f"{len(rows)} rows")
    add("cohort membership and order match images 5 to 9 per class by sorted name",
        [r["file"] for r in rows] == cohort, f"{sum(a == b for a, b in zip([r['file'] for r in rows], cohort))} of {len(cohort)} positions match")
    add("5 images per class", all(sum(1 for r in rows if r["file"].split("/")[0] == w) == PER_CLASS for w in IMAGENET_INDEX))
    add("no file repeats", len({r["file"] for r in rows}) == len(rows))
    lab = [r["target"] == IMAGENET_INDEX.get(r["file"].split("/")[0]) for r in rows]
    add("targets equal the ImageNet-1K index of the class folder", all(lab), f"{sum(lab)} of {len(rows)}")
    shapes = all(len(r["cos_on_blocks"]) == BLOCKS and len(r["cos_off_blocks"]) == BLOCKS and len(r["grn_in_out"]) == BLOCKS for r in rows)
    add("12 blocks per row in every series", shapes)
    vals = [v for r in rows for v in r["cos_on_blocks"] + r["cos_off_blocks"] + [x for p in r["grn_in_out"] for x in p]]
    add("every cosine distance lies in [0, 1]", all(-1e-12 <= v <= 1 + 1e-12 for v in vals), f"{len(vals)} values")
    ident = [close(r["grn_in_out"][k][1], r["cos_on_blocks"][k], 1e-12) for r in rows for k in range(BLOCKS)]
    add("identity: GRN output distance equals fc2-input distance with GRN on", all(ident), f"{sum(ident)} of {len(ident)}")
    ident0 = [close(r["grn_in_out"][0][0], r["cos_off_blocks"][0], 1e-9) for r in rows]
    add("identity: block 1 GRN input with GRN on equals block 1 fc2 input with GRN off (no earlier GRN)", all(ident0), f"{sum(ident0)} of {len(ident0)}")
    preds = all(0 <= r["pred_on"] < 1000 and 0 <= r["pred_off"] < 1000 for r in rows)
    add("predictions are ImageNet-1K indices", preds)

    rec = recompute(rows)
    add("cohort record n=50, start 5, 5 per class", summ["cohort"] == {"start": 5, "per_class": 5, "n": len(rows)})
    for key in ("primary_cos_on_minus_off", "mechanism_grn_out_minus_in"):
        r, s = rec[key], summ[key]
        ok = r["n"] == s["n"] and close(r["mean"], s["mean"]) and close(r["sd"], s["sd"]) and all(close(a, b) for a, b in zip(r["ci95"], s["ci95"]))
        add(f"{key} recomputed matches reported", ok, f"recomputed mean {r['mean']:.6f}, CI {r['ci95'][0]:.6f} to {r['ci95'][1]:.6f}")
    t, s = rec["top1"], summ["top1"]
    ok = (t["on_only"], t["off_only"], t["discordant"]) == (s["on_only"], s["off_only"], s["discordant"]) \
        and close(t["acc_on"], s["acc_on"]) and close(t["acc_off"], s["acc_off"]) and math.isclose(t["p_two_sided"], s["p_two_sided"], rel_tol=1e-9)
    add("top-1 counts and exact McNemar p recomputed match", ok,
        f"on {t['correct_on']} of 50, off {t['correct_off']} of 50, discordant {t['discordant']}, p {t['p_two_sided']:.3e}")
    add("discordant-pair floor of 10 met", t["discordant"] >= 10, f"{t['discordant']}")
    add("outcome label recomputed from PROTOCOL.md rules matches", rec["outcome"] == summ["outcome"], rec["outcome"])
    return checks, rec


def main():
    res_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results/extension-run-1")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results/extension-validation.json")
    rpath = os.path.join(res_dir, "results.json")
    data = json.load(open(rpath))
    cohort = expected_cohort()
    checks, rec = check(data, cohort)

    receipt = os.path.join(res_dir, "receipt-1.json.gz")
    if os.path.exists(receipt):
        rc = json.loads(gzip.open(receipt).read())
        same = rc["returncode"] == 0 and json.loads(rc["stdout"]) == data["summary"]
        checks.append({"name": "receipt return code 0 and its stdout summary equals results.json summary", "ok": same, "detail": receipt.split(PKG + "/")[-1]})
    run_record = os.path.join(PKG, "results/extension-run.json")
    if res_dir.endswith("extension-run-1"):
        checks.append({"name": "results/extension-run.json outcome equals recomputed outcome",
                       "ok": json.load(open(run_record))["outcome"] == rec["outcome"], "detail": rec["outcome"]})
    wpaths = []
    for root, _, files in os.walk(os.path.join(WEIGHTS_GLOB_ROOT, "snapshots", WEIGHTS_REV)):
        wpaths += [os.path.join(root, f) for f in files if f == "model.safetensors"]
    wok = len(wpaths) == 1 and sha256(wpaths[0]) == WEIGHTS_SHA256
    checks.append({"name": "weights sha256 at the pinned revision equals PROTOCOL value", "ok": wok, "detail": WEIGHTS_SHA256[:16]})
    from timm.data import ImageNetInfo
    names = ImageNetInfo().label_names()
    checks.append({"name": "class index table agrees with timm ImageNetInfo", "ok": all(names.index(w) == k for w, k in IMAGENET_INDEX.items()),
                   "detail": f"{sum(names.index(w) == k for w, k in IMAGENET_INDEX.items())} of {len(IMAGENET_INDEX)} synsets"})
    img_hashes = {f: sha256(os.path.join(VAL_DIR, f)) for f in cohort}
    cohort_digest = hashlib.sha256("".join(f"{f} {h}\n" for f, h in img_hashes.items()).encode()).hexdigest()
    checks.append({"name": "all 50 cohort images readable and hashed", "ok": len(img_hashes) == 50, "detail": f"cohort digest {cohort_digest}"})

    def rejected(mutate):
        d = copy.deepcopy(data)
        mutate(d)
        c, _ = check(d, cohort)
        return not all(x["ok"] for x in c)

    dev_file = sorted(f for f in os.listdir(os.path.join(VAL_DIR, "n01440764")) if f.lower().endswith(".jpeg"))[0]

    def reorder(d):
        d["rows"][0], d["rows"][1] = d["rows"][1], d["rows"][0]

    def score_change(d):
        d["rows"][3]["cos_off_blocks"][4] += 0.05

    def membership(d):
        d["rows"][0]["file"] = f"n01440764/{dev_file}"

    def label_flip(d):
        d["rows"][7]["target"] = 217 if d["rows"][7]["target"] != 217 else 0

    def summary_edit(d):
        d["summary"]["top1"]["on_only"] += 1

    def outcome_edit(d):
        d["summary"]["outcome"] = "H0 scale only"

    def pred_flip(d):
        r = next(x for x in d["rows"] if x["pred_on"] == x["target"])
        r["pred_on"] = (r["target"] + 1) % 1000

    def drop_row(d):
        d["rows"].pop()

    corruption = [{"name": n, "rejected": rejected(f)} for n, f in [
        ("reorder: swap rows 1 and 2", reorder), ("score change: one off-block distance plus 0.05", score_change),
        ("membership change: swap in a development-slice image", membership), ("label flip: one target changed", label_flip),
        ("prediction flip: one correct GRN-on prediction made wrong", pred_flip), ("summary count edit", summary_edit),
        ("outcome label edit", outcome_edit), ("drop one row", drop_row)]]

    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corruption)
    record = {"validator": "validate/validate_extension.py",
              "label": "separately implemented local validation",
              "inputs": {os.path.relpath(rpath, PKG): sha256(rpath), "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
              "cohort_image_digest": cohort_digest,
              "passed": passed, "checks": checks, "corruption_tests": corruption,
              "recomputed": {"primary_endpoint": rec["primary_cos_on_minus_off"]["mean"],
                             "primary_ci95": rec["primary_cos_on_minus_off"]["ci95"],
                             "primary_sd": rec["primary_cos_on_minus_off"]["sd"],
                             "mechanism_mean": rec["mechanism_grn_out_minus_in"]["mean"],
                             "mechanism_ci95": rec["mechanism_grn_out_minus_in"]["ci95"],
                             "top1_correct_on": rec["top1"]["correct_on"], "top1_correct_off": rec["top1"]["correct_off"],
                             "discordant_on_only": rec["top1"]["on_only"], "discordant_off_only": rec["top1"]["off_only"],
                             "mcnemar_p": rec["top1"]["p_two_sided"], "n": rec["primary_cos_on_minus_off"]["n"],
                             "outcome": rec["outcome"]}}
    if os.path.exists(out):
        sys.exit(f"{out} exists; validation records are never overwritten")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "unrejected": [c["name"] for c in corruption if not c["rejected"]], "recomputed": record["recomputed"]}, indent=1))


if __name__ == "__main__":
    main()
