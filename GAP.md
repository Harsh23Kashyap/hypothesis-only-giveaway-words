# Gap

## Demonstrated

Poliak et al. (*SEM 2018) train an InferSent BiLSTM on the hypothesis sentence alone, with no premise, for ten NLI datasets. On SNLI it reaches 69.17% on dev and 69.00% on test, against a majority-class rate of 33.82% and 34.28% (Table 2). Section 6.1 counts p(l given w) = count(w, l) / count(w) over SNLI dev hypotheses and lists words that predict one label: for example "Nobody" is contradiction in 52 of 52 dev hypotheses, "sleeping" in 0.88 of 108 (Figure 3). Figure 2 counts, per label, how many dev hypotheses contain at least one word whose p(l given w) is at or above a threshold. The assumptions: standard SNLI splits, NLTK tokens, 300-dimensional GloVe vectors, the label set restricted to the three gold labels.

## Reproducible here

- The Figure 3 SNLI panel and the Figure 2 SNLI curve: pure counting over the 9,842 labelled dev hypotheses, on CPU in seconds.
- The Table 2 ordering for SNLI (hypothesis-only far above majority) with a bag-of-words logistic regression trained on the 549,367 labelled train hypotheses. This is a stand-in for InferSent, so the accuracy is an effect check, not an exact match.
- Not reproduced: the other nine datasets, InferSent itself, the GloVe pipeline.

## Weakness

The paper shows that give-away words exist (Figure 3) and that a hypothesis-only model scores well (Table 2), but it does not connect the two: it does not measure how much of the hypothesis-only accuracy depends on the listed words. Figure 3 is computed on dev, the same split the accuracy is reported on, and Section 6.5 lists multi-word and syntactic cues as open. A reader cannot tell from the paper whether removing a short word list would cost a few points or most of the gap above majority.

## Prior work

Gururangan et al. (NAACL 2018, "Annotation Artifacts in Natural Language Inference Data", https://aclanthology.org/N18-2017/) is cited in the chosen paper as concurrent work that also classifies NLI examples from the hypothesis alone. It was not read for this package (quick depth), so its exact analyses are not described here. No search for later work that masks give-away words and measures the accuracy drop was done (quick depth), so the idea is not claimed as new.

## Outcomes

- Useful: masking the give-away word list lowers hypothesis-only test accuracy by at least 2 percentage points more than masking a frequency-matched list of label-neutral words, with the paired test significant at 0.05.
- Tie: the 95% interval of that paired difference lies inside plus or minus 0.5 percentage points.
- Failure or inconclusive: anything else, including a difference in the other direction.
