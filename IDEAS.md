# Ideas

## Candidates

1. Give-away word masking. Choose a short list of words with high p(l given w) on SNLI train, delete them from test hypotheses, and measure the drop in hypothesis-only accuracy against deleting a frequency-matched list of words with near-uniform label distributions. Cost: one logistic regression fit and a few predictions.
2. Length as a cue. Section 6.5 names the correlation between hypothesis length and label as open. Fit a classifier on hypothesis token count alone and report its accuracy against majority on SNLI dev and test. Cost: seconds.
3. Train-versus-dev word lists. Figure 3 is computed on dev. Compute the same top-10 lists on train and report how many of the 30 dev words survive, as a check that the lists are not dev-sample noise. Cost: seconds.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Gururangan et al., "Annotation Artifacts in Natural Language Inference Data" (NAACL 2018, https://aclanthology.org/N18-2017/), cited in the chosen paper as concurrent work on hypothesis-only classifiers and label-associated words. Whether it or later work already reports a masking ablation like candidate 1 was not checked.

## Chosen hypothesis

Candidate 1. Mechanism: a bag-of-words hypothesis-only classifier puts large weights on words whose train p(l given w) is skewed toward one label, so deleting those words should move its predictions toward the remaining, weaker evidence and cost accuracy. Hypothesis: deleting the 50 most frequent train words with p(l given w) of at least 0.6 lowers test accuracy more than deleting 50 frequency-matched words whose largest p(l given w) is at most 0.45. The outcomes can be told apart: a drop difference of 2 points or more supports it; a difference inside plus or minus 0.5 points is a tie (the classifier spreads its evidence over many words); a smaller or reversed difference is a failure. The mechanism check: among test hypotheses whose prediction changes under the give-away deletion, the share whose original prediction equalled the deleted word's majority train label should exceed one half.
