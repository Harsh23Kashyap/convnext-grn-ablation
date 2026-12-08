"""Clean rerun of the sealed runner into results/rerun-1 without editing it."""
import importlib.util
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW_DIR = os.path.join(PKG, "results/rerun-1")

spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts/run_extension.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.OUT_DIR = NEW_DIR
mod.preflight.__defaults__ = (PKG, NEW_DIR)

if __name__ == "__main__":
    if os.path.exists(os.path.join(NEW_DIR, "results.json")):
        sys.exit(f"{NEW_DIR}/results.json exists")
    mod.main()
