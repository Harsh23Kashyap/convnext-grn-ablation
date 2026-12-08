# scripts

- baseline_dev.py: the Figure 4 baseline check on the 50-image development slice (outside tolerance; see BASELINE_FIDELITY.md).
- run_extension.py: the sealed extension run on the evaluation cohort; writes results/extension-run-1 and refuses to overwrite it.
- rerun_clean.py: runs the sealed runner unchanged into results/rerun-1; refuses to overwrite it.

Run them with environment/.venv/bin/python, and through `prt heavy` on the shared laptop.
