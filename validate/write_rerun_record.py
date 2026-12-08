"""Write results/rerun.json from compare_rerun.py output. Refuses to overwrite an existing record."""
import json
import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PKG, "results/rerun.json")

RUN_CMD = ("mkdir -p private/tmp/pycprefix results/rerun-1 && PYTHONDONTWRITEBYTECODE=1 "
           "PYTHONPYCACHEPREFIX=private/tmp/pycprefix HF_HUB_OFFLINE=1 TORCHINDUCTOR_FORCE_DISABLE_CACHES=1 "
           "python3 -m prt heavy -- environment/.venv/bin/python -B scripts/rerun_clean.py")
CMP_CMD = "environment/.venv/bin/python -B validate/compare_rerun.py"


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists")
    res = json.loads(subprocess.run([sys.executable, "-B", os.path.join(PKG, "validate/compare_rerun.py")],
                                    check=True, capture_output=True, text=True).stdout)
    record = {
        "label": "clean rerun",
        "environment": "existing locked venv (environment/uv.lock), no new build; bytecode writing off, "
                       "pycache redirected to private/tmp, HF hub offline, torch inductor caches off",
        "commands": [RUN_CMD, CMP_CMD],
        "original": "results/extension-run-1/results.json",
        "rerun": "results/rerun-1/results.json",
        "compared": ["rows[].file", "rows[].target", "rows[].pred_on", "rows[].pred_off",
                     "rows[].cos_on_blocks", "rows[].cos_off_blocks", "rows[].grn_in_out",
                     "summary.primary_cos_on_minus_off", "summary.mechanism_grn_out_minus_in",
                     "summary.top1", "summary.outcome", "summary.cohort"],
        "excluded_fields": ["summary.seconds"],
        "tolerances": {"exact": ["rows[].file", "rows[].target", "rows[].pred_on", "rows[].pred_off",
                                 "summary.top1", "summary.outcome", "summary.cohort"],
                       "abs": 1e-6},
        "rows_compared": res["rows_compared"],
        "max_abs_float_difference": res["max_abs_float_difference"],
        "outcome_original": res["outcome_original"],
        "outcome_rerun": res["outcome_rerun"],
        "matched": res["matched"],
        "n_differences": res["n_differences"],
        "differences": res["differences"],
    }
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "n_differences": record["n_differences"],
                      "max_abs": record["max_abs_float_difference"]}))


if __name__ == "__main__":
    main()
