# Claims

Every sentence and number intended for the site or the email, with its evidence. Labels follow PACKAGE_STANDARD.md.

## C1

With GRN on, the mean channel cosine distance at the fc2 input over 12 blocks was 0.350; with GRN gamma and beta set to zero it was 0.088, over 50 Imagenette images.

- Label: actual local execution
- Evidence: results/extension-run-1/results.json#/rows, results/extension-validation.json
- Display values: 0.350, 0.088, 12, 50

## C2

The paired change (GRN on minus off) had mean 0.262 and 95% CI 0.254 to 0.271 over 50 of 50 images; the registered target was a CI lower bound of at least 0.02.

- Label: actual local execution
- Evidence: results/extension-run-1/results.json#/summary/primary_cos_on_minus_off, PROTOCOL.md, results/extension-validation.json
- Display values: 0.262, 0.254, 0.271, 50, 0.02, 95%

## C3

Top-1 on the 10 classes fell from 34 of 50 with GRN on to 0 of 50 with GRN off; all 34 discordant pairs were correct only with GRN on (exact McNemar p = 1.2e-10).

- Label: actual local execution
- Evidence: results/extension-run-1/results.json#/summary/top1, results/extension-validation.json
- Display values: 10, 34, 50, 0, 1.2e-10

## C4

With GRN on, cosine distance at the GRN output minus that at the GRN input had mean 0.155 and 95% CI 0.150 to 0.161 over 50 images.

- Label: actual local execution
- Evidence: results/extension-run-1/results.json#/summary/mechanism_grn_out_minus_in, results/extension-validation.json
- Display values: 0.155, 0.150, 0.161, 50, 95%

## C5

A separately implemented validator passed 21 of 21 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json
- Display values: 21, 8

## C6

A clean rerun matched 50 of 50 rows, with predictions exact and every cosine distance within 1e-6.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 50, 1e-6

## C7

On a 50-image development slice with Atto checkpoints, measured after GELU, V2 FCMAE averaged 0.104 over 12 blocks against 0.336 for supervised V1 Atto, the reverse of the Base ordering in Figure 4; model size, data, V1 recipe and analysis code all differ and were not separated.

- Label: actual local execution
- Evidence: results/baseline-dev/baseline-dev.json, BASELINE_FIDELITY.md
- Display values: 50, 0.104, 12, 0.336, 4

## C8

Scope: one model size (Atto), 10 Imagenette classes, and GRN made identity at inference without retraining; the accuracy collapse shows dependence on GRN, not that lost diversity causes it.

- Label: actual local execution
- Evidence: PROTOCOL.md, FINDINGS.md
- Display values: 10
