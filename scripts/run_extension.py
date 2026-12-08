"""Sealed evaluation run: GRN on versus off at inference in convnextv2_atto.fcmae_ft_in1k."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity

COHORT_START = 5
COHORT_PER_CLASS = 5
OUT_DIR = os.path.join(PKG, "results/extension-run-1")


def preflight(pkg=PKG, out_dir=OUT_DIR):
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit(f"seal check failed: {changed}")
    if os.path.exists(os.path.join(out_dir, "results.json")):
        raise SystemExit(f"{out_dir}/results.json exists; start a new run directory")


def grn_io_hooks(model, gp, store):
    hooks = []
    for i, m in enumerate(gp.mlp_modules(model)):
        def hook(mod, inp, out, i=i):
            store.append((i, gp.channel_cosine_distance(inp[0][0].reshape(-1, inp[0].shape[-1])),
                          gp.channel_cosine_distance(out[0].reshape(-1, out.shape[-1]))))
        hooks.append(m.grn.register_forward_hook(hook))
    return hooks


def main():
    preflight()
    import numpy as np
    import torch
    import grnprobe as gp
    import analysis
    torch.set_num_threads(4)
    os.makedirs(OUT_DIR, exist_ok=True)
    progress = os.path.join(OUT_DIR, "progress.jsonl")
    cohort = gp.image_slice(COHORT_START, COHORT_PER_CLASS)
    model = gp.load_model("v2_ft")
    tfm = gp.transform_for(model)
    rows, t0 = [], time.time()
    for k, (wnid, path) in enumerate(cohort):
        x = gp.load_image(path, tfm)
        target = gp.imagenet_index(wnid)
        io = []
        hooks = grn_io_hooks(model, gp, io)
        try:
            on, logits_on = gp.probe_image(model, x, where="fc2_input")
        finally:
            for h in hooks:
                h.remove()
        saved = gp.set_grn(model, enabled=False)
        try:
            off, logits_off = gp.probe_image(model, x, where="fc2_input")
        finally:
            gp.set_grn(model, enabled=True, saved=saved)
        rows.append({"file": os.path.relpath(path, gp.VAL_DIR), "target": target,
                     "cos_on_blocks": on.tolist(), "cos_off_blocks": off.tolist(),
                     "grn_in_out": [[a, b] for _, a, b in io],
                     "pred_on": int(logits_on.argmax()), "pred_off": int(logits_off.argmax())})
        if k % 25 == 0:
            integrity.append_progress(progress, {"done": k + 1, "of": len(cohort), "seconds": round(time.time() - t0, 1)})
    diff = [float(np.mean(r["cos_on_blocks"]) - np.mean(r["cos_off_blocks"])) for r in rows]
    mech = [float(np.mean([b - a for a, b in r["grn_in_out"]])) for r in rows]
    on_ok = [r["pred_on"] == r["target"] for r in rows]
    off_ok = [r["pred_off"] == r["target"] for r in rows]
    primary = analysis.paired_summary(diff)
    acc = analysis.mcnemar_exact(on_ok, off_ok)
    summary = {"cohort": {"start": COHORT_START, "per_class": COHORT_PER_CLASS, "n": len(rows)},
               "primary_cos_on_minus_off": primary,
               "mechanism_grn_out_minus_in": analysis.paired_summary(mech),
               "top1": acc,
               "outcome": analysis.classify(primary["ci95"], 100 * (acc["acc_on"] - acc["acc_off"])),
               "seconds": round(time.time() - t0, 1)}
    with integrity.open_new(os.path.join(OUT_DIR, "results.json"), "x") as f:
        json.dump({"summary": summary, "rows": rows}, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
