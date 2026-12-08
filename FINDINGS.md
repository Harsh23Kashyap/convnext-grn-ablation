# Findings: GRN switched off at inference in ConvNeXt V2 Atto

Paper: ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders (arXiv 2301.00808v1). Model: timm convnextv2_atto.fcmae_ft_in1k. Data: 50 Imagenette validation images (images 5 to 9 of each of 10 classes by sorted file name). Evidence label: actual local execution, checked by a separately implemented local validation and a clean rerun.

## Primary result

With GRN on, the mean channel cosine distance at the fc2 input, averaged over the 12 blocks, was 0.350; with GRN gamma and beta set to zero it was 0.088. The paired change (on minus off) over 50 of 50 images had mean 0.262, sd 0.031 and 95% CI 0.254 to 0.271. The registered H1 target was a CI lower bound of at least 0.02, so the target was met.

Top-1 on the 10 classes over 1,000-way logits fell from 34 of 50 (GRN on) to 0 of 50 (GRN off). All 34 discordant pairs were correct only with GRN on (floor 10); exact McNemar p = 1.2e-10. The sealed rule in src/analysis.py labels this outcome H1 diversity.

## Control

The control is the same model, weights and 50 images with GRN on. It differs from the treatment only in the two GRN parameter vectors. Its values are the "on" numbers above: cosine distance 0.350 at the fc2 input and top-1 34 of 50.

## Mechanism check

With GRN on, the cosine distance at the GRN output minus that at the GRN input in the same forward pass had mean 0.155 and 95% CI 0.150 to 0.161 over 50 images. GRN itself raises channel diversity at its own position.

## What failed

The baseline check against Figure 4 of the paper was outside tolerance. That figure reports Base models on 1,000 ImageNet-1K validation images. Our check used Atto checkpoints on a development slice of 50 Imagenette images (images 0 to 4 of each class), measured after GELU. Under that setup the V2 FCMAE checkpoint had a mean of 0.104 over 12 blocks and 0.052 at the last block, against 0.336 and 0.224 for the supervised V1 Atto checkpoint (trained by timm with a different recipe from the paper's V1). The paper's Base ordering puts V2 FCMAE above V1, so this differs from it. The setups differ in model size, data, the V1 training recipe and possibly the analysis code, which is not released. These causes were not separated. Two of the three stated tolerance criteria failed. MAE ViT-B gave 0.36 to 0.39 after the first block, which matches the 0.35 to 0.40 read off the figure. The extension does not rely on the cross-model ordering.

The post-GELU position in V2 is the GRN input. The mechanism check shows diversity rising across GRN, which fits the low post-GELU V2 values. This is a possible link only: the baseline used the pre-trained FCMAE checkpoint, the extension used the fine-tuned one, and the FCMAE post-GRN curves were not run.

## Limits

- One model size (Atto, 3.7M parameters), one data set (10 Imagenette classes, 50 images) and one ablation (GRN made identity at inference, no retraining).
- Zeroing GRN at inference moves every later layer off the inputs it was trained on. The top-1 collapse to 0 of 50 shows the trained network depends on GRN. It does not show that the lost diversity causes the loss.
- No Base model, no ImageNet-1K validation, no model fine-tuned without GRN, and no V1 FCMAE comparison (those weights are not released).

## Checks

- Separately implemented local validation: 21 of 21 checks passed, and 8 of 8 planted corruptions were rejected. Primary endpoint, mechanism check, top-1 counts, McNemar p and outcome label were recomputed from the 50 raw rows and matched the producer within 1e-9.
- Clean rerun: 50 of 50 rows matched; predictions exact and every cosine distance within 1e-6 (max absolute difference 0.0); outcome label H1 diversity in both.

## Unrun

- Post-GELU and post-GRN curves for the V2 FCMAE pre-trained checkpoint on the evaluation cohort.
- Novelty search for later work that ablates GRN at inference.
