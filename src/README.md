# src

- grnprobe.py: loads the pinned timm checkpoints (refuses a weight file whose sha256 differs), switches GRN off by zeroing gamma and beta, and records per-block channel cosine distance at the fc2 input and across GRN.
- analysis.py: the sealed analysis rule: paired mean and 95% CI, top-1 counts, exact McNemar test, outcome label.

Both files are sealed in results/freeze.json; do not edit them.
