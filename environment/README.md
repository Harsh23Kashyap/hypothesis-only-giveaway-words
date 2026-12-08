# Environment

Setup on a fresh macOS or Linux machine with uv installed:

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

The scripts read SNLI parquet files from the path in src/hyponly.py (CACHE). To use another location, download the train, validation and test parquet files of https://huggingface.co/datasets/stanfordnlp/snli, check them against the sha256 values in FEASIBILITY.md, and change CACHE.

Runs:

- scripts/run_baseline.py: dev baseline, writes results/baseline/.
- scripts/dev_power.py: dev discriminating-power check, writes results/dev-power/.
- scripts/run_extension.py [run-name]: the sealed extension on the test cohort; refuses to start if results/freeze.json is missing or any sealed file changed, and refuses to overwrite an existing run directory.
