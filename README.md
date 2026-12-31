# GRN switched off at inference in ConvNeXt V2 Atto

[Open the study and case explorer](https://harsh23kashyap.github.io/convnext-grn-ablation/)


An independent study of ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders (Woo et al., CVPR 2023, arXiv 2301.00808v1).

## Question

The paper says Global Response Normalization (GRN) keeps feature channels diverse and so prevents feature collapse. In the released Atto fine-tuned checkpoint, how much channel diversity and accuracy is lost when GRN is made identity at inference?

## Finding

- Treatment: GRN gamma and beta set to zero in timm `convnextv2_atto.fcmae_ft_in1k`. Control: the same model, weights and images with GRN on.
- Mean channel cosine distance at the fc2 input over 12 blocks: 0.350 with GRN on, 0.088 with GRN off, over 50 Imagenette validation images. Paired change 0.262, 95% CI 0.254 to 0.271 (registered target: lower bound at least 0.02, met).
- Top-1 on the 10 classes: 34 of 50 with GRN on, 0 of 50 with GRN off; all 34 discordant pairs correct only with GRN on (exact McNemar p = 1.2e-10).
- Mechanism check, GRN on: GRN output minus GRN input cosine distance 0.155, 95% CI 0.150 to 0.161.
- Limit: zeroing GRN without retraining moves every later layer off its training inputs, so the accuracy loss does not show that lost diversity is the cause.

## What was reproduced, extended and built

- Reproduction check of Figure 4 (feature cosine distance): outside tolerance. On 50 development images at Atto size, the V2 FCMAE checkpoint ranked below the supervised V1 checkpoint (mean 0.104 against 0.336), the reverse of the paper's Base ordering. Model size, data, the V1 recipe and the unreleased analysis code all differ; these causes were not separated. See BASELINE_FIDELITY.md and FINDINGS.md.
- Extension: the sealed GRN ablation above (PROTOCOL.md), with a separately implemented validation and a clean rerun.
- Site: a static page with one case viewer over the 50 evaluation images (block ladder per image, fc2 or GRN mechanism view, pin to compare, export).

## Install and run

Python 3.12 and uv:

    cd environment
    uv sync --python 3.12 --frozen
    .venv/bin/python -m pytest -q ../tests

Weights and data are fetched into a shared cache; see environment/README.md for the revisions and sha256 values. The sealed run, validator and rerun:

    environment/.venv/bin/python scripts/run_extension.py
    environment/.venv/bin/python validate/validate_extension.py
    environment/.venv/bin/python scripts/rerun_clean.py
    environment/.venv/bin/python validate/compare_rerun.py

The runner and the rerun refuse to write into a folder that already holds results.json, so the recorded runs cannot be overwritten. To validate into a new file: `environment/.venv/bin/python validate/validate_extension.py results/extension-run-1 "$(mktemp -d)/validation.json"`.

Site (Node.js and npm):

    cd website
    npm ci
    npm run build
    npm run check
    npm run preview

## Evidence labels

- Primary result, control, top-1 and mechanism check: actual local execution.
- Validation: separately implemented local validation (21 of 21 checks, 8 of 8 planted corruptions rejected).
- Rerun: clean rerun (50 of 50 rows matched, max absolute difference 0.0).
- Site: locally QA checked. Deployment: awaiting deployment.
- FCMAE pre-trained post-GRN curves and a novelty search: unrun.

## Limits

One model size (Atto, 3.7M parameters), one data set (10 Imagenette classes, 50 evaluation images), one inference-time ablation, no retraining, no Base model, no ImageNet-1K validation set.

## Licenses and credits

Our code is MIT (LICENSE). Model weights, data and third-party code keep their own terms; see DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. Image files are not bundled because Imagenette images fall under ImageNet terms.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
