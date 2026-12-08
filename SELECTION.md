# Paper selection

Depth: quick, speed first. Two candidates shortlisted; the first passed the feasibility gate, so the second was not scored.

## Candidate 1: Hypothesis Only Baselines in Natural Language Inference

- Venue and year: *SEM 2018 (Seventh Joint Conference on Lexical and Computational Semantics), pages 180 to 191.
- Authors: Adam Poliak, Jason Naradowsky, Aparajita Haldar, Rachel Rudinger, Benjamin Van Durme. Van Durme is last author (senior). Affiliations on the paper: all five at Johns Hopkins University; Haldar also at BITS Pilani, Goa Campus.
- Open access: https://aclanthology.org/S18-2023.pdf and https://arxiv.org/abs/1805.01042v1
- Code: https://github.com/azpoliak/hypothesis-only-NLI at commit b045230437b5ba74b9928ca2bac5e21ae57876b9. No LICENSE, LICENSE.md, LICENSE.txt or COPYING file on the default branch (all HTTP 404, checked 2026-12-06). The clone stays in private/ and is not copied; the mechanism is reimplemented. The code is Python 2.7 with PyTorch and 840B-token GloVe vectors, so it is not used to run anything.
- Data: SNLI 1.0 (Bowman et al., 2015), license CC BY-SA 4.0 per the Hugging Face dataset card (stanfordnlp/snli, parquet files). Public.

### Feasibility gate

- Authorship: pass. Van Durme is a co-author, JHU affiliation on the paper.
- Access: pass. Open PDF on the ACL Anthology and arXiv.
- Artifact: partial. Code exists but has no license and needs Python 2.7, so the reproduction is a separately implemented reimplementation with pip packages (pandas, nltk, scikit-learn).
- Data: pass. SNLI is public under CC BY-SA 4.0; train, validation and test parquet files total well under 100 MB.
- Compute fit: pass. The reproduced results are (a) the p(l|w) word-label counts behind Figure 2 (SNLI panel) and Figure 3 (SNLI panel), computed on the SNLI development set, which is counting over 9,842 hypotheses, and (b) the hypothesis-only accuracy against the majority baseline on SNLI dev and test (Table 2, 69.17 vs 33.82 dev, 69.00 vs 34.28 test), with a scikit-learn bag-of-words logistic regression standing in for the paper's InferSent BiLSTM. Conservative estimate: under 5 minutes per run on a laptop CPU, so about 10 minutes including the clean rerun. No LLM generation.
- Scale: pass. The full SNLI dataset fits; no downscaling is needed for the effect (a hypothesis-only gain over a 3-way majority prior near 34%) to show.
- Gate result: PASS, with the stated limit that the classifier is a stand-in, so Table 2 accuracy is compared as an effect (well above majority), not as an exact match.

### Substance scores

- Scientific value (30): 24. The paper made hypothesis-only baselines a standard check for NLI datasets.
- Centrality (25): 23. Senior-author paper in his decompositional semantics and NLI line of work.
- Headroom (20): 14. The give-away word analysis invites a clear follow-up (for example, how much of the hypothesis-only accuracy a short list of high p(l|w) words carries).
- Scale invariance (15): 14. Runs at full scale on a CPU.
- Application and fit (10): 8. A small, checkable dataset audit tool fits a static site.
- Total: 83 of 100.

## Candidate 2: Uncertain Natural Language Inference

- Venue and year: ACL 2020 (arXiv 1909.03042, comment "Accepted to ACL 2020").
- Authors (from arXiv): Tongfei Chen, Zhengping Jiang, Adam Poliak, Keisuke Sakaguchi, Benjamin Van Durme.
- Not assessed further: candidate 1 passed the gate first. Code, data licenses and scores were not checked.

## Chosen paper

Chosen paper: Hypothesis Only Baselines in Natural Language Inference (Poliak, Naradowsky, Haldar, Rudinger, Van Durme, *SEM 2018). It passed the gate first, it runs on public data with pip packages in minutes, and its primary analysis is plain counting plus a linear classifier.
