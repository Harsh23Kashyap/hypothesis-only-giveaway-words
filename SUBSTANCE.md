# Substance

## What an expert learns

On 6,500 SNLI test hypotheses, deleting 50 give-away words of the Figure 3 kind costs a bag-of-words hypothesis-only classifier 6.52 points against unmasked (about 20% of its 32.22-point margin above majority) and 5.89 points more than deleting 50 frequency-matched near-uniform words (95% interval 4.93 to 6.86); after refitting the model without each list the gap shrinks to 2.86 points.

## Strongest objection

The classifier is bag-of-words logistic regression, not the paper's InferSent BiLSTM, so the share of accuracy tied to single words may be larger here than in a model that can use word order and multi-word cues. The interval also treats rows as independent although SNLI writes about three hypotheses per premise, so the real interval is likely wider; the target of 2.0 points sits 2.93 points below the lower bound, so the conclusion would need a large clustering effect to change.

## Auditor verdict

Accept. 14 of 14 claims trace to saved results (results/extension/run-1/primary.json, results/baseline/baseline.json, results/extension-validation.json, results/rerun.json); separation and privacy scans pass. The result is narrow but not thin: a 5.89-point paired gap on 6,500 rows with a sealed target, an independent validator (22 of 22) and a matching rerun (21 of 21). Details in AUDIT.md.
