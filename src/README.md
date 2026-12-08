# src

hyponly.py holds the shared logic: SNLI loading and filtering, NLTK tokenizing, the p(l given w) table, the Figure 3 word lists, the give-away and control list selection, word deletion and the bag-of-words logistic regression. It is sealed by results/freeze.json, so any change needs an amendment. CACHE is the local path of the SNLI parquet files.
