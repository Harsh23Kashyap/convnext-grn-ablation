# validate

- validate_extension.py: separate validation written without importing the producer code; recomputes every summary from the 50 raw rows and rejects 8 planted corruptions. Arguments: results folder and output file.
- compare_rerun.py: compares results/rerun-1 with results/extension-run-1 under the PROTOCOL.md rerun tolerance.
- write_rerun_record.py: writes results/rerun.json from the comparison; refuses to overwrite it.
