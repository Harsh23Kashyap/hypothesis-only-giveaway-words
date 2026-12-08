# tests

test_hyponly.py: 9 unit tests on small synthetic inputs: tokenizing, p(l given w) counts, deletion, give-away and control list selection, the paired summary and McNemar test, the required sample size, cohort determinism, and the runner's refusal to start without the seal, with a changed sealed file or over an existing output. No SNLI data needed. Run with environment/.venv/bin/python -m pytest -q tests.
