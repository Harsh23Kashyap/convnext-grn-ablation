"""Development-slice baseline (Figure 4 ordering) and discriminating-power inputs. Not the sealed run."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

import numpy as np
import torch
from prt import integrity
import grnprobe as gp

torch.set_num_threads(4)
out_dir = os.path.join(PKG, "results/baseline-dev")
os.makedirs(out_dir, exist_ok=True)
dev = gp.image_slice(0, 5)
record = {"slice": "first 5 images per class by sorted file name", "n_images": len(dev),
          "files": [os.path.relpath(p, gp.VAL_DIR) for _, p in dev], "curves": {}}
t0 = time.time()
for key in ("v2_fcmae", "v1_sup", "vit_mae"):
    model = gp.load_model(key)
    tfm = gp.transform_for(model)
    per_image = np.stack([gp.probe_image(model, gp.load_image(p, tfm))[0] for _, p in dev])
    record["curves"][key] = {"mean": per_image.mean(0).tolist(), "sd": per_image.std(0, ddof=1).tolist()}
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"model": key, "seconds": round(time.time() - t0, 1)})

model = gp.load_model("v2_ft")
tfm = gp.transform_for(model)
rows = []
for wnid, p in dev:
    x = gp.load_image(p, tfm)
    target = gp.imagenet_index(wnid)
    on, lo = gp.probe_image(model, x, where="fc2_input")
    saved = gp.set_grn(model, enabled=False)
    off, lf = gp.probe_image(model, x, where="fc2_input")
    gp.set_grn(model, enabled=True, saved=saved)
    rows.append({"file": os.path.relpath(p, gp.VAL_DIR), "cos_on": float(on.mean()), "cos_off": float(off.mean()),
                 "correct_on": int(lo.argmax()) == target, "correct_off": int(lf.argmax()) == target})
record["grn_ablation_dev"] = rows
record["seconds"] = round(time.time() - t0, 1)
with integrity.open_new(os.path.join(out_dir, "baseline-dev.json"), "x") as f:
    json.dump(record, f, indent=1)
print(json.dumps({k: [round(v, 3) for v in c["mean"]] for k, c in record["curves"].items()}))
d = np.array([r["cos_on"] - r["cos_off"] for r in rows])
print("dev paired diff on-off mean", round(d.mean(), 4), "sd", round(d.std(ddof=1), 4),
      "acc_on", sum(r["correct_on"] for r in rows), "acc_off", sum(r["correct_off"] for r in rows), "of", len(rows))
