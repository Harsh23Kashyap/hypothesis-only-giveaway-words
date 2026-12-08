# validate

- validate_extension.py <run> <out-name or ->: recomputes the primary endpoint and its checks from results/extension/<run>/primary.json, the SNLI parquet files and PROTOCOL.md without importing the run code, then runs 5 planted corruptions. With "-" it prints only; otherwise it writes results/<out-name> and refuses to overwrite.
- compare_rerun.py <run> <rerun> <command>: compares two run directories field by field and writes results/rerun.json once.
