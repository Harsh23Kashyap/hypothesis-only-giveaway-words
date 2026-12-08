# scripts

- run_baseline.py: SNLI dev baseline (majority rate, Figure 3, Figure 2, hypothesis-only accuracy), writes results/baseline/.
- dev_power.py: discriminating-power check on dev used to size the test cohort, writes results/dev-power/.
- run_extension.py <run-name>: the sealed extension on 6,500 test rows, writes results/extension/<run-name>/. It checks the seal first and refuses to overwrite a run.

All three refuse to overwrite earlier results.
