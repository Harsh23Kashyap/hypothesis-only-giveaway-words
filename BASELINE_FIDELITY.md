# Baseline fidelity

Written before the baseline ran on 2026-12-06. The Verdict section is filled after the run.

## Reported

- Table 2, SNLI row: hypothesis-only 69.17 dev and 69.00 test; majority 33.82 dev and 34.28 test.
- Figure 3, SNLI panel: ten words per label (entailment, neutral, contradiction), words with at least 5 dev occurrences ranked by frequency, each with p(l given w) and its count. Example: Nobody 1.00 (52), sleeping 0.88 (108), tall 0.93 (44), instrument 0.90 (20).
- Figure 2, SNLI panel: per label, hypotheses containing at least one word with p(l given w) at or above x. Read off the rendered plot only, no table of values.
- The authors release code but no prediction files, logs or checkpoints for SNLI, so this is a small reimplemented baseline, not a released-output replay.

## Ours

- Data: SNLI 1.0 from the Hugging Face parquet export, labelled rows only (label not -1), rows dropped when either sentence is all digits, as in the authors' conversion script.
- Tokens: NLTK NLTKWordTokenizer (the word-level part of nltk.word_tokenize, without the punkt sentence splitter, which needs a data download). Then, for the p(l given w) counts, tokens are split on spaces and "." and "?" are removed, as in the authors' analysis script.
- Classifier: scikit-learn logistic regression on binary bag-of-words unigram and bigram counts (min_df 2, C = 1.0, lbfgs, max_iter 1000), trained on train hypotheses only, scored on dev. Stand-in for InferSent with GloVe.
- Development slice: SNLI dev only. Test is not scored in this stage.

## Tolerance

- Majority rate on dev: equal to 33.82 at two decimals.
- Figure 3: at least 25 of the 30 listed words appear with the same count and with p(l given w) within 0.01 of the printed value. Words that differ are listed.
- Figure 2: at x = 0, each label count within 3% of the label's dev total; the ordering at x = 1.0 is reported against the approximate plot reading (about 500, 1,050 and 1,250), with no numeric tolerance because the values were read from an image.
- Table 2 ordering: bag-of-words hypothesis-only dev accuracy at least 60.0, so at least 26 points above majority. The paper's 69.17 is not a target for a different model.

## Verdict

Filled after the run on 2026-12-06 (actual local execution, scripts/run_baseline.py, 140.6 s, output results/baseline/baseline.json and progress.jsonl; this first run predates the receipt helper, so it has no gzip receipt).

- Majority rate on dev: 3,329 of 9,842 entailment = 33.82. Within tolerance.
- Figure 3: all 30 printed words are found with the printed count and with p(l given w) within 0.01 (30 of 30). Our top-10 lists match 27 of 30 slots. The 3 other slots are ties: neutral "tries" and "owner" (15, 0.87) tie with "favorite" and "been" (15, 0.87), and contradiction "sleeps" (20, 0.95) ties with "naked" (20, 0.95); the paper's tie order is not stated. Within tolerance.
- Figure 2 at x = 0: 3,329, 3,235 and 3,278, equal to the label totals. At x = 1.0: entailment 501, neutral 1,247, contradiction 1,068, against the plot reading of about 500, 1,050 and 1,250 with no legend. The three values match the reading as a set; which curve is neutral cannot be checked from the image.
- Table 2 ordering: bag-of-words hypothesis-only dev accuracy 67.27 (6,621 of 9,842), 33.45 points above majority. Within tolerance (at least 60.0). The paper's InferSent model reports 69.17.
- Decision: baseline within tolerance on every stated item; proceed.
