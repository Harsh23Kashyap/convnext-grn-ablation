# Protocol: GRN switched off at inference in ConvNeXt V2 Atto

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `python3 -m prt seal` (results/freeze.json). Development slice already used (results/exposure-ledger.md); evaluation cohort not opened.

## Question

In the released ConvNeXt V2 Atto fine-tuned on ImageNet-1K, does GRN at inference raise channel diversity at its output, and does top-1 accuracy depend on it?

## Hypothesis

GRN divides each channel's spatial L2 norm by the mean over channels and adds gamma * (X * Nx) + beta to X. If this competition keeps channels distinct, zeroing gamma and beta (GRN becomes identity) lowers the channel cosine distance at the fc2 input.

- H1 (diversity): 95% CI lower bound of the paired change (on minus off) is at least 0.02, and top-1 drops by at least 2 points.
- H0 (scale only): the CI lies inside plus or minus 0.01, and top-1 drops by at least 2 points.
- H2 (redundant): the CI lies inside plus or minus 0.01, and top-1 changes by less than 2 points.
- Anything else is inconclusive.

## Data

Imagenette 2, 320 px validation split, from https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz (sha256 569b4497c98db6dd29f335d1f109cf315fe127053cedf69010d047f0188e158c), 3,925 images in 10 ImageNet classes. Labels are the class folder names mapped to ImageNet-1K indices through timm's ImageNetInfo. Weights: timm/convnextv2_atto.fcmae_ft_in1k at revision 2de59190576d00653aabde4bcd4af7525a93ad1b, sha256 checked on load.

## Evaluation cohort

Rule fixed now: images 5 to 9 (zero-based) of each class by sorted file name, 50 images. The development slice was images 0 to 4 of each class (50 images), used for the baseline and the power calculation only.

## Methods

One forward pass per image with GRN on and one with GRN gamma and beta set to zero, restored after each image. Preprocessing is the checkpoint's timm data config (224 px center crop, bicubic). Cosine distance per block: activation reshaped to (positions, channels), each channel L2-normalised (eps 1e-12), mean over all C^2 pairs of (1 - cos) / 2, float64. Primary position: the input of fc2 in each of the 12 blocks (GRN output when on, GELU output when off). Mechanism check: with GRN on, per block, cosine distance of the GRN output minus that of the GRN input on the same forward pass. Runner: scripts/run_extension.py; analysis: src/analysis.py.

## Control

The same model, weights and images with GRN on. This is the strongest equally informed control: it differs from the treatment only in the two GRN parameter vectors.

## Primary endpoint

Per-image paired change in channel cosine distance at the fc2 input, mean over 12 blocks, GRN on minus GRN off. Numerical target for H1: 95% CI lower bound at least 0.02.

## Analysis plan

- Independent unit: the image. No clustering adjustment; classes are balanced (5 per class).
- Discriminating power: on the development slice the paired change had sd 0.0276. A 95% CI half-width of 0.01 (the precision floor, half the H1 margin) needs n = (1.96 * 0.0276 / 0.01)^2 = 30 images. 50 images (half-width about 0.0077) keeps class balance and allows for a larger sd on unseen images. The design does not depend on the cross-model ordering that the baseline failed to show.
- Method: paired t interval for the primary endpoint; exact McNemar test on top-1 (GRN on versus off).
- Discordant-pair floor: fewer than 10 discordant pairs makes the accuracy comparison inconclusive.
- Equivalence margin for a tie: plus or minus 0.01 on the primary endpoint; 2 points on top-1.
- Seeds: none needed; inference is deterministic and the cohort is fixed by file name.
- Inconclusive: any CI that matches none of H1, H0, H2, or a failure under Failure handling.

## Secondary measures

- Top-1 on the 10 classes over 1,000-way logits, GRN on and off, with McNemar counts.
- Per-block cosine distance at the fc2 input, on and off.
- Mechanism check: per-block GRN output minus GRN input cosine distance (paired t interval over images). A positive interval means GRN itself raises diversity at its position, which would also explain the low post-GELU V2 values in the baseline.

## Costs

CPU inference only: 50 images, two passes through a 3.7M parameter model, plus cosine distance on up to 1,280 channels per block. The development run of 50 images through four models took 991.6 s wall time on a heavily shared machine; this run is expected to be a small fraction of that.

## Rerun tolerance

A clean rerun must reproduce every predicted class exactly and every cosine distance within 1e-6 absolute; the outcome label must match.

## Failure handling

Failed attempts keep their receipt and logs. A weight sha256 mismatch, a state dict mismatch or a changed seal stops the run. Any correction is AMENDMENT-1.md and a new run directory (results/extension-run-2); results/extension-run-1 is never overwritten.

## Validation scope

Covers one model size (Atto), one data set (10 Imagenette classes) and one ablation (GRN made identity at inference). It does not test Base size, ImageNet-1K validation, fine-tuning without GRN, or the V1 FCMAE comparison (no released weights).

## Unrun

- The sealed run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The clean rerun and the separately implemented validation.
- Post-GELU and post-GRN curves for V2 FCMAE (pre-trained, not fine-tuned) on the evaluation cohort.
- Novelty search for later work that ablates GRN at inference.
