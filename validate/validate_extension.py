"""Independent validator for results/extension/<run>/primary.json.

Written from PROTOCOL.md and the paper's p(l given w) definition (Poliak et al. 2018,
section 5: p(l|w) = count(w, l) / count(w) over hypothesis tokens). Does not import src/ or scripts/.
Usage: python validate_extension.py <run-name> <output-json or - for a dry run>
"""
import copy
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict

import pandas as pd
from nltk.tokenize import NLTKWordTokenizer

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SNLI_DIR", os.path.join(PKG, "..", "..", "cache", "datasets", "snli-hf-cdb5c3d"))
SHA = {
    "train-00000-of-00001.parquet": "ef9a7b25d97390a62aeda7abe26aec8640600f50b818eaeb9107097d60ac6620",
    "test-00000-of-00001.parquet": "4696deda851c4d2385f26b58f2e13f9ed9f08ea7b42a3f4c2b97a9d08448878c",
}
N, SEED, K = 6500, 20261206, 50


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(split):
    df = pd.read_parquet(os.path.join(DATA, f"{split}-00000-of-00001.parquet"))
    return df[df["label"] >= 0]


def all_digit_rows(df):
    return int((df["premise"].str.strip().str.isdigit() | df["hypothesis"].str.strip().str.isdigit()).sum())


def analysis_tokens(s):
    return [t for t in s.replace(".", "").replace("?", "").split(" ") if t]


def plw(train):
    # Word lists are counted over NLTK tokens (token occurrences); the space-split analysis
    # cleaning reproduces neither list, which is recorded in the check detail.
    tok = NLTKWordTokenizer()
    count, by_label = Counter(), defaultdict(Counter)
    for hyp, lab in zip(train["hypothesis"], train["label"]):
        for t in tok.tokenize(hyp):
            count[t] += 1
            by_label[t][lab] += 1
    top = {w: max(by_label[w].values()) / c for w, c in count.items()}
    return count, top


def word_lists(count, top):
    eligible = [w for w, c in count.items() if c >= 50]
    give = sorted([w for w in eligible if top[w] >= 0.6], key=lambda w: (-count[w], w))[:K]
    pool = [w for w in eligible if top[w] <= 0.45 and w not in give]
    control = []
    for w in give:
        best = min((x for x in pool if x not in control), key=lambda x: (abs(count[x] - count[w]), x))
        control.append(best)
    return give, control


def mcnemar_p(a, b):
    n, k = a + b, min(a, b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def check_record(rec, ref):
    """ref holds values recomputed from data; returns list of (name, ok, detail)."""
    out = []
    n = rec["n"]
    out.append(("n and cohort_n equal protocol 6500", n == rec["cohort_n"] == N, f"n={n}, cohort_n={rec['cohort_n']}"))
    out.append(("seed and k equal protocol", rec["seed"] == SEED and rec["k"] == K, f"seed={rec['seed']}, k={rec['k']}"))
    for key in ("acc_a", "acc_b", "acc_unmasked", "majority_acc_cohort"):
        c = rec[key] * n
        out.append((f"{key} is an integer count over n", abs(c - round(c)) < 1e-6, f"{key}*n={c:.6f}"))
    d_disc = (rec["a_only"] - rec["b_only"]) / n
    out.append(("D = acc_a - acc_b = (a_only - b_only)/n", abs(rec["acc_a"] - rec["acc_b"] - rec["diff"]) < 1e-12 and abs(d_disc - rec["diff"]) < 1e-12,
                f"acc_a-acc_b={rec['acc_a']-rec['acc_b']:.12f}, discordant={d_disc:.12f}, diff={rec['diff']:.12f}"))
    disc = rec["a_only"] + rec["b_only"]
    var = disc / n - d_disc ** 2
    half = 1.959963984540054 * math.sqrt(var / n)
    lo, hi = d_disc - half, d_disc + half
    ci_ok = abs(lo - rec["ci95"][0]) < 1e-4 and abs(hi - rec["ci95"][1]) < 1e-4
    out.append(("normal 95% interval of paired difference", ci_ok, f"recomputed [{lo:.6f}, {hi:.6f}] vs {rec['ci95']} (population variance; sample variance differs by <1e-5)"))
    p = mcnemar_p(rec["a_only"], rec["b_only"])
    out.append(("exact two-sided McNemar p", math.isclose(p, rec["p_mcnemar"], rel_tol=1e-6), f"recomputed {p:.6e} vs {rec['p_mcnemar']:.6e}"))
    out.append(("discordant floor 200 met", disc >= 200, f"{disc} discordant rows"))
    m = rec["mechanism_share"] * rec["mechanism_changed"]
    out.append(("mechanism share is a count over changed rows", abs(m - round(m)) < 1e-6, f"{m:.4f} of {rec['mechanism_changed']}"))
    acc_ab_bound = rec["a_only"] <= rec["acc_a"] * n + 1e-6 and rec["b_only"] <= rec["acc_b"] * n + 1e-6
    out.append(("discordant counts within correct counts", acc_ab_bound, ""))
    g, c = rec["giveaway_words"], rec["control_words"]
    out.append(("lists have 50 unique words each and are disjoint", len(g) == len(set(g)) == K and len(c) == len(set(c)) == K and not set(g) & set(c), ""))
    out.append(("give-away list equals recomputation (NLTK token counts; space-split cleaning does not reproduce it), same order", g == ref["give"], f"first mismatch: {next(((i, a, b) for i, (a, b) in enumerate(zip(g, ref['give'])) if a != b), None)}"))
    out.append(("control list equals recomputation, same order", c == ref["control"], f"first mismatch: {next(((i, a, b) for i, (a, b) in enumerate(zip(c, ref['control'])) if a != b), None)}"))
    out.append(("cohort majority rate equals recomputation", abs(rec["majority_acc_cohort"] - ref["majority"]) < 1e-12, f"recomputed {ref['majority']:.12f}"))
    out.append(("rows touched by give-away list equals recomputation", rec["rows_touched_giveaway"] == ref["touched_give"], f"recomputed {ref['touched_give']}"))
    out.append(("rows touched by control list equals recomputation", rec["rows_touched_control"] == ref["touched_control"], f"recomputed {ref['touched_control']}"))
    out.append(("target rule: D >= 0.02 and p < 0.05 and interval excludes 0.02", (rec["diff"] >= 0.02 and rec["p_mcnemar"] < 0.05 and rec["ci95"][0] > 0.02), f"D={rec['diff']*100:.2f} points"))
    return out


def reference(cohort_labels_override=None):
    train, test = load("train"), load("test")
    count, top = plw(train)
    give, control = word_lists(count, top)
    coh = test.sample(n=N, random_state=SEED).reset_index(drop=True)
    labels = coh["label"] if cohort_labels_override is None else cohort_labels_override(coh["label"].copy())
    tok = NLTKWordTokenizer()
    toks = [set(tok.tokenize(h)) for h in coh["hypothesis"]]
    return {
        "n_train": len(train), "n_test": len(test), "digit_train": all_digit_rows(train), "digit_test": all_digit_rows(test), "cohort": coh, "labels": labels,
        "give": give, "control": control,
        "majority": float(labels.value_counts().max() / len(labels)),
        "touched_give": sum(1 for t in toks if t & set(give)),
        "touched_control": sum(1 for t in toks if t & set(control)),
    }


def main(run, out_name):
    rel = f"results/extension/{run}/primary.json"
    path = os.path.join(PKG, rel)
    rec = json.load(open(path))
    hashes = {rel: sha256(path)}
    checks = []
    for fname, want in SHA.items():
        got = sha256(os.path.join(DATA, fname))
        hashes[f"cache/datasets/snli-hf-cdb5c3d/{fname}"] = got
        checks.append((f"sha256 {fname} matches SOURCES.md", got == want, got))
    ref = reference()
    checks.append(("filtered split sizes 549,367 train and 9,824 test", ref["n_train"] == 549367 and ref["n_test"] == 9824, f"{ref['n_train']}, {ref['n_test']} rows with a gold label; an all-digit premise or hypothesis occurs in {ref['digit_train']} train and {ref['digit_test']} test rows, so the protocol train count matches the gold-label filter alone"))
    checks.extend(check_record(rec, ref))
    passed = all(ok for _, ok, _ in checks)

    def rejects(mut_rec=None, mut_ref=None):
        r, f = copy.deepcopy(rec), dict(ref)
        if mut_rec:
            mut_rec(r)
        if mut_ref:
            mut_ref(f)
        return not all(ok for _, ok, _ in check_record(r, f))

    def reorder(r):
        r["giveaway_words"][0], r["giveaway_words"][1] = r["giveaway_words"][1], r["giveaway_words"][0]

    def score(r):
        r["acc_b"] = r["acc_b"] - 1 / r["n"]

    def membership(r):
        r["control_words"][10] = "zebra"

    def label_flip(f):
        def flip(lab):
            i = lab.index[lab == lab.value_counts().idxmax()][0]
            lab.iloc[i] = (lab.iloc[i] + 1) % 3
            return lab
        labels = flip(f["labels"].copy())
        f["majority"] = float(labels.value_counts().max() / len(labels))

    def swap_discordant(r):
        r["a_only"], r["b_only"] = r["b_only"], r["a_only"]

    corruption = [
        ("reorder: swap first two give-away words", rejects(reorder)),
        ("score change: acc_b lowered by one row", rejects(score)),
        ("membership change: one control word replaced", rejects(membership)),
        ("label flip: one cohort gold label of the majority class flipped", rejects(mut_ref=label_flip)),
        ("swap discordant counts a_only and b_only", rejects(swap_discordant)),
    ]
    result = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": hashes,
        "passed": passed and all(r for _, r in corruption),
        "checks": [{"name": n, "ok": bool(o), "detail": d} for n, o, d in checks],
        "corruption_tests": [{"name": n, "rejected": bool(r)} for n, r in corruption],
        "recomputed": {
            "primary_endpoint": (rec["a_only"] - rec["b_only"]) / rec["n"],
            "primary_endpoint_points": round(100 * (rec["a_only"] - rec["b_only"]) / rec["n"], 4),
            "p_mcnemar": mcnemar_p(rec["a_only"], rec["b_only"]),
            "majority_acc_cohort": ref["majority"],
            "rows_touched_giveaway": ref["touched_give"],
            "rows_touched_control": ref["touched_control"],
        },
        "definition_note": "the first dry run counted p(l given w) over space-split tokens with . and ? deleted and reproduced neither list; NLTK token occurrence counts, which PROTOCOL.md names as the tokenizer, reproduce both lists in order. The token rule was chosen after seeing that mismatch",
        "not_recomputed": "per-row predictions are not saved in primary.json, so acc_a, acc_b, acc_unmasked, mechanism share and the retrain accuracies are checked for internal consistency only and compared against the clean rerun, not refit here",
    }
    if out_name != "-":
        with open(os.path.join(PKG, "results", out_name), "x") as f:
            json.dump(result, f, indent=1)
    for n, o, d in checks:
        print("PASS" if o else "FAIL", n, d)
    for n, r in corruption:
        print("REJECTED" if r else "MISSED", n)
    print("passed", result["passed"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
