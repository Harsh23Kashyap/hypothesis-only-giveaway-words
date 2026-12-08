# Feasibility

## Tools

- Python 3.13.14 (selected by uv 0.11.31 from Homebrew).
- uv project in environment/: numpy 2.3.5, pandas 2.3.3, pyarrow 22.0.0, scipy 1.16.3, scikit-learn 1.7.2, nltk 3.9.2, pytest 8.4.2. Lockfile environment/uv.lock (22 packages resolved).
- No GPU, no model download, no NLTK data download (NLTKWordTokenizer needs none).

## Install commands used

```
cd environment
uv lock
uv sync
```

## Inputs

SNLI 1.0 Hugging Face parquet export in the shared cache folder datasets/snli-hf-cdb5c3d. sha256: train ef9a7b25d97390a62aeda7abe26aec8640600f50b818eaeb9107097d60ac6620, validation 00f5ed8deaed007fef3022f0215b287efbab815b1bb31ac3f3ff4f4129d41ffe, test 4696deda851c4d2385f26b58f2e13f9ed9f08ea7b42a3f4c2b97a9d08448878c. After the label and all-digit filters: 549,367 train, 9,842 dev and 9,824 test rows.

## Preflight results

- Unit tests: 9 of 9 pass (environment/.venv/bin/python -m pytest -q tests).
- Baseline on dev: 140.6 s on the laptop CPU, through the heavy lock (see BASELINE_FIDELITY.md).
- Discriminating-power check on dev: 109.4 s, receipt results/dev-power/receipt.json.gz.
- Extension estimate: three logistic regression fits of about 100 s each plus masking, so about 6 minutes. Not run.
