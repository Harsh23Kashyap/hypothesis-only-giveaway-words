"""Hypothesis-only NLI analysis on SNLI: p(l given w) counts, a bag-of-words classifier, word masking."""
import os
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from nltk.tokenize import NLTKWordTokenizer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression

CACHE = "../../cache/datasets/snli-hf-cdb5c3d"
FILES = {
    "train": "train-00000-of-00001.parquet",
    "dev": "validation-00000-of-00001.parquet",
    "test": "test-00000-of-00001.parquet",
}
LABELS = ["entailment", "neutral", "contradiction"]
_TOK = NLTKWordTokenizer()


def tokenize(sentence):
    return " ".join(_TOK.tokenize(sentence.strip()))


def load(split, cache=CACHE):
    df = pd.read_parquet(os.path.join(cache, FILES[split]))
    df = df[df["label"].isin([0, 1, 2])]
    digits = df["premise"].str.isdigit() | df["hypothesis"].str.isdigit()
    df = df[~digits].reset_index(drop=True)
    df["hyp"] = df["hypothesis"].map(tokenize)
    df["gold"] = df["label"].map(lambda i: LABELS[i])
    return df


def analysis_words(hyp):
    """Token cleaning used by the authors' plot-vocab.py."""
    return [w.replace(".", "").replace("?", "") for w in hyp.split()]


def plw_table(hyps, labels):
    """Per word: total count and count per label, over token occurrences."""
    total = Counter()
    per = defaultdict(Counter)
    for hyp, lab in zip(hyps, labels):
        for w in analysis_words(hyp):
            total[w] += 1
            per[w][lab] += 1
    rows = [{"word": w, "count": n, **{l: per[w][l] for l in LABELS}} for w, n in total.items()]
    t = pd.DataFrame(rows)
    for l in LABELS:
        t["p_" + l] = t[l] / t["count"]
    t["p_max"] = t[["p_" + l for l in LABELS]].max(axis=1)
    t["argmax"] = t[["p_" + l for l in LABELS]].idxmax(axis=1).str[2:]
    return t


def top_words(table, label, min_count=5, min_p=0.8, k=10):
    """Figure 3 style list: frequent words with high p(label given w)."""
    sel = table[(table["count"] >= min_count) & (table["p_" + label] >= min_p)]
    return sel.sort_values(["count", "p_" + label], ascending=False).head(k)


def figure2_curve(hyps, labels, table, xs):
    """Per label: hypotheses with at least one word whose p(label given w) >= x."""
    p = {l: dict(zip(table["word"], table["p_" + l])) for l in LABELS}
    best = {l: [] for l in LABELS}
    for hyp, lab in zip(hyps, labels):
        best[lab].append(max((p[lab].get(w, 0.0) for w in analysis_words(hyp)), default=0.0))
    return {l: [int(np.sum(np.array(best[l]) >= x)) for x in xs] for l in LABELS}


def make_vectorizer():
    return CountVectorizer(lowercase=False, token_pattern=r"\S+", ngram_range=(1, 2), min_df=2, binary=True)


def fit_classifier(hyps, labels, seed=0):
    vec = make_vectorizer()
    x = vec.fit_transform(hyps)
    clf = LogisticRegression(C=1.0, max_iter=1000, random_state=seed)
    clf.fit(x, labels)
    return vec, clf


def predict(vec, clf, hyps):
    return clf.predict(vec.transform(hyps))


def mask(hyp, words):
    """Delete every token whose analysis form is in words."""
    return " ".join(t for t, a in zip(hyp.split(), analysis_words(hyp)) if a not in words)


def giveaway_and_control(table, k=50, min_count=50, giveaway_p=0.6, neutral_p=0.45):
    """k frequent skewed words, and for each the unused near-uniform word closest in count."""
    give = table[(table["count"] >= min_count) & (table["p_max"] >= giveaway_p) & (table["word"] != "")]
    give = give.sort_values(["count", "word"], ascending=[False, True]).head(k)
    pool = table[(table["count"] >= min_count) & (table["p_max"] <= neutral_p) & (table["word"] != "")]
    pool = pool.sort_values("word").reset_index(drop=True)
    used, control = set(), []
    for n in give["count"]:
        cand = pool[~pool["word"].isin(used)]
        if cand.empty:
            break
        j = (cand["count"] - n).abs().idxmin()
        used.add(cand.at[j, "word"])
        control.append(cand.at[j, "word"])
    return list(give["word"]), control


def paired_summary(gold, pred_a, pred_b):
    """Accuracy of a and b, the paired difference a minus b, discordant counts and a normal 95% interval."""
    gold, pred_a, pred_b = map(np.asarray, (gold, pred_a, pred_b))
    ca, cb = pred_a == gold, pred_b == gold
    n = len(gold)
    d = ca.astype(float) - cb.astype(float)
    diff = d.mean()
    se = d.std(ddof=1) / np.sqrt(n) if n > 1 else float("nan")
    return {
        "n": int(n), "acc_a": float(ca.mean()), "acc_b": float(cb.mean()), "diff": float(diff),
        "ci95": [float(diff - 1.96 * se), float(diff + 1.96 * se)],
        "a_only": int(np.sum(ca & ~cb)), "b_only": int(np.sum(~ca & cb)),
    }


def mcnemar_exact(a_only, b_only):
    from scipy.stats import binomtest
    m = a_only + b_only
    return 1.0 if m == 0 else float(binomtest(a_only, m, 0.5).pvalue)


def required_n(discordant_rate, diff, half_width):
    """Paired cohort size so the 95% interval of the difference has the given half-width."""
    var = max(discordant_rate - diff ** 2, 1e-12)
    return int(np.ceil(1.96 ** 2 * var / half_width ** 2))


def masking_experiment(vec, clf, train_table, df, k=50):
    """Accuracy with give-away words deleted versus frequency-matched near-uniform words deleted."""
    give, control = giveaway_and_control(train_table, k=k)
    gset, cset = set(give), set(control)
    hyps, gold = list(df["hyp"]), np.asarray(df["gold"])
    base = predict(vec, clf, hyps)
    pg = predict(vec, clf, [mask(h, gset) for h in hyps])
    pc = predict(vec, clf, [mask(h, cset) for h in hyps])
    out = paired_summary(gold, pc, pg)
    out["p_mcnemar"] = mcnemar_exact(out["a_only"], out["b_only"])
    out["acc_unmasked"] = float((base == gold).mean())
    out["giveaway_words"], out["control_words"] = give, control
    argmax = dict(zip(train_table["word"], train_table["argmax"]))
    changed = np.flatnonzero(pg != base)
    hits = 0
    for i in changed:
        labs = {argmax[w] for w in analysis_words(hyps[i]) if w in gset}
        hits += base[i] in labs
    out["mechanism_changed"] = int(len(changed))
    out["mechanism_share"] = float(hits / len(changed)) if len(changed) else float("nan")
    out["rows_touched_giveaway"] = int(sum(any(w in gset for w in analysis_words(h)) for h in hyps))
    out["rows_touched_control"] = int(sum(any(w in cset for w in analysis_words(h)) for h in hyps))
    return out
