# Findings

Paper: Poliak, Naradowsky, Haldar, Rudinger and Van Durme, "Hypothesis Only Baselines in Natural Language Inference" (*SEM 2018). Question: how much of a hypothesis-only classifier's SNLI accuracy depends on a short list of label-skewed words of the kind the paper lists in Figure 3?

## Primary result

On 6,500 SNLI test hypotheses (seed 20261206), a bag-of-words logistic regression trained on hypotheses only scored 59.66% (3,878 of 6,500) after we deleted 50 give-away words (train p(l given w) at least 0.6) from each hypothesis.

The control deleted 50 frequency-matched words whose largest train p(l given w) is at most 0.45. Scored by the same model on the same rows, it reached 65.55% (4,261 of 6,500).

The paired difference D is 5.89 percentage points (95% interval 4.93 to 6.86). 716 rows were right only with the control deletion and 333 only with the give-away deletion (1,049 discordant rows; the floor was 200). Exact McNemar p = 8.2e-33. The sealed target was D of at least 2.0 with p below 0.05, and it was met. The interval excludes 2.0. Label: actual local execution, run once with no amendments (312.4 s).

## Context beside the primary

- Unmasked accuracy on the same 6,500 rows: 66.18% (4,302 of 6,500). The cohort majority rate is 33.97% (2,208 of 6,500), so the model sits 32.22 points (2,094 of 6,500 rows) above majority, the same ordering as the paper's Table 2 (InferSent 69.00 test, majority 34.28 on the full test set).
- Deleting the give-away list cost 6.52 points against unmasked (424 of 6,500 rows), or about 20% of the 32.22-point margin above majority. Deleting the control list cost 0.63 points (41 of 6,500 rows).
- The two lists touched a similar number of rows: 2,286 for the give-away list and 2,470 for the control.
- Mechanism check: 793 rows changed prediction under the give-away deletion. In 732 of them (0.923), the unmasked prediction was the majority train label of one of the deleted words. The protocol expected more than 0.5.
- Retrain with deletion (secondary): when the model was refit on train with each list deleted, it scored 63.11% (4,102 of 6,500) with the give-away words deleted and 65.97% (4,288 of 6,500) with the control words deleted, a gap of 2.86 points. Part of the lost signal comes back through other words once the model is refit. No interval or test was planned for this gap.

## Baseline before the extension (SNLI dev)

- Majority rate on dev: 33.82% (3,329 of 9,842), equal to the paper's value.
- Figure 3, SNLI panel: all 30 printed words found with the printed count and p(l given w) within 0.01 (30 of 30).
- Bag-of-words hypothesis-only dev accuracy: 67.27% (6,621 of 9,842). The paper's InferSent model reports 69.17, so this is a different model, not an exact match.

## Checks

- Separately implemented local validation: a validator that does not import the run code recomputed D, the interval, the McNemar p, the integer counts behind each accuracy, both 50-word lists from train, the cohort majority rate and the rows touched. 22 of 22 checks passed and 5 of 5 planted corruptions were rejected.
- Clean rerun into a new run directory with the same locked environment: 21 of 21 compared fields equal the first run exactly.

## What failed or changed

- Counting p(l given w) over space-split tokens did not reproduce either 50-word list. Counting NLTK token occurrences reproduced both. The token rule was settled after we saw that mismatch, and the validation record says so.
- The all-digit sentence filter as written drops 1 train row. The protocol's train count of 549,367 equals the gold-label filter alone.

## Limits

- One dataset (SNLI), one classifier family (bag-of-words logistic regression, not the paper's InferSent BiLSTM) and one list size (50). The result says nothing about the paper's other nine datasets or about neural hypothesis-only models.
- SNLI has about three hypotheses per premise. The interval treats rows as independent, so it is likely too narrow. No premise-clustered interval was computed.
- The paper does not measure the effect of deleting its listed words, so this result does not contradict it. It adds a number for this setup only.
- Per-row predictions were not saved. The validator checked the accuracies, mechanism share and retrain accuracies for internal consistency and against the rerun, but did not refit the model.
- Novelty was not searched. Gururangan et al. (NAACL 2018) study similar hypothesis-only artifacts and were not read here.

## Unrun

- Premise-clustered interval: not implemented.
- List sizes other than 50, and InferSent with GloVe: not run.
- Other NLI datasets from the paper: not run.
