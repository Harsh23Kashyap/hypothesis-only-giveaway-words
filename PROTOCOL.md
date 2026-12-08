# Protocol: give-away word masking for a hypothesis-only SNLI classifier

## Status at registration

UNRUN; locally frozen on 2026-12-06 by python3 -m prt seal (results/freeze.json). The baseline and the discriminating-power check ran on SNLI dev only. The SNLI test split has not been scored.

## Question

How much of a hypothesis-only classifier's SNLI accuracy depends on a short list of label-skewed words of the kind Poliak et al. (*SEM 2018) list in Figure 3?

## Hypothesis

Deleting the 50 most frequent train words with p(l given w) of at least 0.6 from test hypotheses lowers the accuracy of a bag-of-words hypothesis-only classifier by at least 2.0 percentage points more than deleting 50 frequency-matched train words whose largest p(l given w) is at most 0.45. Mechanism: the classifier's large weights sit on label-skewed words, so removing them moves predictions away from the label those words favour.

## Data

SNLI 1.0 Hugging Face parquet export (sha256 values in FEASIBILITY.md), CC BY-SA 4.0. Rows with a gold label and no all-digit sentence: 549,367 train, 9,842 dev, 9,824 test. Tokens from NLTK NLTKWordTokenizer; word lists use the authors' analysis cleaning (split on spaces, delete "." and "?").

## Evaluation cohort

Rule fixed now: 6,500 rows drawn from the 9,824 filtered test rows by pandas DataFrame.sample with random_state 20261206 (scripts/run_extension.py, cohort). 6,500 is the dev-based requirement of 6,159 rows for a 1.0 point 95% half-width, rounded up to the next 500. The development slice (dev, 9,842 rows) was used before the seal for the baseline and the power check and is not part of the cohort.

## Methods

- Classifier: logistic regression (C = 1.0, lbfgs, max_iter 1000, random_state 0) on binary unigram and bigram counts (min_df 2, case kept) of train hypotheses only. Fitted once on unmasked train.
- Word lists, from train only: give-away list = the 50 words with train count at least 50 and largest p(l given w) at least 0.6, ranked by count. Control list = for each give-away word in order, the unused word with train count at least 50 and largest p(l given w) at most 0.45 whose count is closest.
- Conditions on the cohort: give-away words deleted; control words deleted; unmasked.
- Mechanism check: among cohort rows whose prediction changes under the give-away deletion, the share whose unmasked prediction equals the majority train label of one of the deleted words. Expected above 0.5 (dev value 0.923 of 1,219 changed rows).

## Control

Deleting the frequency-matched, near-uniform control list, scored by the same fitted classifier on the same rows. It removes as many word types of similar frequency (dev: 3,672 rows touched against 3,436 for the give-away list), so a difference is attributable to label skew, not to deleting frequent words.

## Primary endpoint

D = accuracy with control words deleted minus accuracy with give-away words deleted, in percentage points, on the 6,500-row cohort. Numerical target: D at least 2.0 with exact McNemar p below 0.05.

## Analysis plan

- Independent unit: one test hypothesis; the two masked conditions are paired on it.
- Clustering: SNLI writes about three hypotheses per premise. The primary interval treats rows as independent; this is stated as a limit.
- Interval: normal 95% interval of the mean paired difference.
- Minimum detectable effect and sample size: dev discordant rate 0.163 and dev D 5.34 points (95% interval 4.55 to 6.14) give a required n of 6,159 for a 1.0 point half-width; at n = 6,500 the half-width is about 0.97 points and the 80% power MDE about 1.39 points.
- Discordant-pair floor: at least 200 rows correct in exactly one condition; fewer is inconclusive.
- Equivalence margin for a tie: the 95% interval inside plus or minus 0.5 points.
- Test: exact two-sided McNemar (binomial on discordant pairs).
- Seeds: cohort 20261206, classifier 0. One run.
- Inconclusive: the interval includes 2.0 or the floor is not met, and the tie rule does not apply.

## Secondary measures

- Unmasked cohort accuracy and cohort majority rate (the Table 2 ordering on test rows).
- Retrain-with-deletion: accuracy when the classifier is refit on train with each list deleted, scored on the cohort with the same list deleted. Shows whether other words make up the lost signal.
- Rows touched by each list; mechanism share.

## Costs

Laptop CPU only. Dev baseline 140.6 s and dev power check 109.4 s measured. Extension estimate about 6 minutes (three fits). No downloads, no paid services.

## Rerun tolerance

A clean rerun into a new run directory must reproduce every accuracy and D exactly (fixed seeds, deterministic lbfgs on the same machine); across machines, D within 0.2 points.

## Failure handling

The runner refuses to start without the seal or with a changed sealed file, and refuses to overwrite an existing primary.json. A failed attempt keeps its directory and progress log; a fix is written as AMENDMENT-1.md and run in results/extension/run-2.

## Validation scope

The design is checked on SNLI dev and covers one dataset, one classifier family (bag-of-words logistic regression, not the paper's InferSent BiLSTM) and one list size (50). A result says nothing about the other nine datasets in the paper or about neural hypothesis-only models.

## Unrun

- The extension itself: cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py run-1
- A premise-clustered interval is not implemented.
- List sizes other than 50 and InferSent are not run.
