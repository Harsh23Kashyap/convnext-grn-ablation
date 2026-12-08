# Environment

Python 3.12 with pinned packages in `pyproject.toml` and the lockfile `uv.lock` (uv 0.11.31).

    cd environment
    uv sync --python 3.12 --frozen
    .venv/bin/python -m pytest -q ../tests

The virtual environment lives in `environment/.venv` and is not part of the package record. Inputs live outside the package in the shared cache:

- Model weights: Hugging Face `model.safetensors` from four timm repositories at the revisions and sha256 values in `src/grnprobe.py` (listed in FEASIBILITY.md). `load_model` downloads into `cache/models/hf` and refuses a file whose sha256 differs. Runs set `HF_HUB_OFFLINE=1` once the files are present.
- Data: Imagenette 2, 320 px, https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz, extracted to `cache/datasets/imagenette2-320/imagenette2-320/val` (3,925 validation images in 10 class folders).

Runs use no credentials; the runner is started with `PATH=/usr/bin:/bin` and the two Hugging Face variables only.
