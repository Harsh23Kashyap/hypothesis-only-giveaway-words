# Claims

Every sentence and number intended for the site or the email, with its evidence. Numbers come from results/extension/run-1/primary.json unless noted. The paper's own values (69.17 dev, 69.00 test, majority 34.28 test) are quoted from Table 2 of the paper, not produced here.

## C1

On 6,500 SNLI test hypotheses, a hypothesis-only bag-of-words classifier scored 59.66% (3,878 of 6,500) with 50 give-away words deleted and 65.55% (4,261 of 6,500) with 50 frequency-matched control words deleted.

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/acc_b, results/extension/run-1/primary.json#/acc_a, results/extension/run-1/primary.json#/n
- Display values: 6,500, 59.66, 3,878, 65.55, 4,261, 50

## C2

The paired difference is 5.89 percentage points (95% interval 4.93 to 6.86), from 716 against 333 discordant rows (1,049 in all), exact McNemar p = 8.2e-33.

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/diff, results/extension/run-1/primary.json#/ci95, results/extension/run-1/primary.json#/a_only, results/extension/run-1/primary.json#/b_only, results/extension/run-1/primary.json#/p_mcnemar
- Display values: 5.89, 4.93, 6.86, 716, 333, 1,049, 8.2e-33, 95

## C3

The sealed target was a difference of at least 2.0 points with p below 0.05; it was met and the interval excludes 2.0.

- Label: actual local execution
- Evidence: PROTOCOL.md, results/extension-run.json
- Display values: 2.0, 0.05

## C4

Unmasked accuracy on the same rows was 66.18% (4,302 of 6,500) against a cohort majority rate of 33.97% (2,208 of 6,500), 32.22 points (2,094 of 6,500 rows) above majority.

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/acc_unmasked, results/extension/run-1/primary.json#/majority_acc_cohort
- Display values: 66.18, 4,302, 33.97, 2,208, 32.22, 2,094

## C5

Deleting the give-away list cost 6.52 points against unmasked (424 of 6,500 rows), about 20% of the margin above majority; deleting the control list cost 0.63 points (41 of 6,500 rows).

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/acc_unmasked, results/extension/run-1/primary.json#/acc_b, results/extension/run-1/primary.json#/acc_a
- Display values: 6.52, 424, 20, 0.63, 41

## C6

The give-away list touched 2,286 rows and the control list 2,470.

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/rows_touched_giveaway, results/extension/run-1/primary.json#/rows_touched_control
- Display values: 2,286, 2,470

## C7

Of 793 rows whose prediction changed under the give-away deletion, 732 (0.923) had an unmasked prediction equal to the majority train label of a deleted word.

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/mechanism_changed, results/extension/run-1/primary.json#/mechanism_share, results/extension-validation.json
- Display values: 793, 732, 0.923

## C8

Refit on train with each list deleted, the model scored 63.11% (4,102 of 6,500) without the give-away words and 65.97% (4,288 of 6,500) without the control words, a gap of 2.86 points with no planned interval or test.

- Label: actual local execution
- Evidence: results/extension/run-1/primary.json#/secondary/retrain_giveaway, results/extension/run-1/primary.json#/secondary/retrain_control
- Display values: 63.11, 4,102, 65.97, 4,288, 2.86

## C9

On SNLI dev the baseline matched the paper's majority rate of 33.82% (3,329 of 9,842) and all 30 printed Figure 3 words (30 of 30); its hypothesis-only accuracy was 67.27% (6,621 of 9,842) against 69.17 for the paper's InferSent model.

- Label: actual local execution
- Evidence: results/baseline/baseline.json#/majority_acc, results/baseline/baseline.json#/hyp_only_acc, results/baseline/baseline.json#/figure3, BASELINE_FIDELITY.md
- Display values: 33.82, 3,329, 9,842, 30, 67.27, 6,621, 69.17, 3

## C10

A validator that does not import the run code passed 22 of 22 checks and rejected 5 of 5 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 22, 5

## C11

A clean rerun into a new directory matched the first run on 21 of 21 compared fields.

- Label: clean rerun
- Evidence: results/rerun.json#/compared
- Display values: 21

## C13

Limits: one dataset, one classifier family, one list size of 50, and an interval that treats rows as independent although SNLI has about three hypotheses per premise.

- Label: locally frozen
- Evidence: PROTOCOL.md
- Display values: 50, 3

## C14

Unrun: a premise-clustered interval, list sizes other than 50, InferSent with GloVe, and the paper's other nine datasets.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 50, 9

## C15

For the 30 SNLI words printed in the paper's Figure 3, our SNLI dev counts and p(l given w) values (10 words for each of 3 labels) are listed per word in the baseline record; 12 of the 30 words are also in the 50-word give-away list chosen from train. Added at the website stage so the word inspector shows only claimed numbers.

- Label: actual local execution
- Evidence: results/baseline/baseline.json#/figure3, results/extension/run-1/primary.json#/giveaway_words
- Display values: 30, 10, 3, 12, 50, 20, 0.90, 12, 0.83, 10, 8, 0.88, 7, 0.86, 5, 1.00, 44, 0.93, 24, 23, 0.85, 17, 0.82, 16, 0.81, 15, 0.87, 108, 53, 52, 50, 49, 0.84, 43, 0.91, 31, 28, 0.95
