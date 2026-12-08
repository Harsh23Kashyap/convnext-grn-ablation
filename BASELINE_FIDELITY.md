# Baseline fidelity

Written 2026-12-05 before the baseline ran.

## Reported

Figure 4 (Section 4) of arXiv 2301.00808v1, Base models, 1,000 ImageNet-1K validation images, cosine distance after GELU per layer, values read off the plot: V2 FCMAE about 0.41 to 0.49 at every layer; supervised V1 about 0.38 to 0.48, with the last layer at about 0.26; MAE ViT about 0.35 to 0.40 after the first layer. The authors release no per-layer outputs or logs for this figure, so this is a smallest-run check, not a released-output replay.

## Ours

- Models: timm Atto checkpoints (V2 FCMAE, supervised V1 trained by timm with a different recipe from the paper's V1) and MAE ViT-B (same family as the paper's MAE reference). Atto has 12 blocks (2, 2, 6, 2) against 36 in Base (corrected after the run from "9 blocks", an arithmetic slip; no tolerance depended on it).
- Data: development slice of 50 Imagenette 320 px validation images (first 5 per class by sorted file name), preprocessed with each checkpoint's timm data config (224 px).
- Metric: as in the paper, all C^2 pairs including the diagonal, channels normalised with eps 1e-12; ViT class token dropped. No V1 FCMAE curve (not released).

## Tolerance

Stated before running. The baseline passes when all three hold on the development slice:
1. V2 FCMAE last-block cosine distance is above supervised V1 last-block cosine distance.
2. Supervised V1 last block is at least 0.05 below its own median over blocks (the late drop).
3. V2 FCMAE mean over blocks is within 0.10 of 0.45 (the midpoint of the read-off Base range); a larger gap is recorded as a scale difference, not a failure, provided 1 and 2 hold.

## Verdict

Run 2026-12-05 (actual local execution), receipt results/baseline-dev/receipt-3.json.gz, output results/baseline-dev/baseline-dev.json, 50 images, 991.6 s wall time on a machine shared with other jobs. Receipts 1 and 2 are failed attempts kept as they are (1: missing output directory; 2: the virtual environment had been removed from the shared cache).

Post-GELU channel cosine distance, mean over the 50 images, per block (12 blocks for Atto, 12 for ViT-B):

| Model | Mean over blocks | Median | Last block |
|---|---|---|---|
| V2 FCMAE Atto | 0.104 | 0.082 | 0.052 |
| Supervised V1 Atto | 0.336 | 0.337 | 0.224 |
| MAE ViT-B | 0.387 | 0.380 | 0.358 |

- Criterion 1 fails: V2 FCMAE last block 0.052 is below supervised V1 last block 0.224.
- Criterion 2 holds: supervised V1 last block 0.224 is 0.113 below its median 0.337.
- Criterion 3 fails: V2 FCMAE mean 0.104 is 0.346 below 0.45.
- MAE ViT-B at 0.36 to 0.39 after the first block matches the read-off 0.35 to 0.40.

Verdict: outside tolerance. At Atto size, on Imagenette, measured after GELU, the released V2 FCMAE checkpoint has the least diverse channels of the three models, the reverse of the Base ordering in Figure 4. Possible causes not separated here: model size, the measurement position (the GRN output in V2 may be where diversity appears), or a difference from the paper's unreleased analysis code. Discrepancy decision: the cross-model ordering is not used as a premise for the extension. The sealed design asks a within-model question that does not need it, and measures cosine distance at both the GRN input and output so the position explanation can be checked.
