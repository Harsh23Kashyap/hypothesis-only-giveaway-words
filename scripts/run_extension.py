"""Sealed extension: give-away word masking on a fixed SNLI test cohort. Refuses to run unsealed or twice."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402
import hyponly as H  # noqa: E402

COHORT_N = 6500
SEED = 20261206
K = 50


def preflight(pkg, out_dir):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        return ["no seal at results/freeze.json"]
    problems = check_seal(pkg)
    if os.path.exists(os.path.join(out_dir, "primary.json")):
        problems.append(f"{out_dir}/primary.json exists; use a new run directory")
    return problems


def cohort(test, n=COHORT_N, seed=SEED):
    return test.sample(n=min(n, len(test)), random_state=seed).reset_index(drop=True)


def main(run_name="run-1"):
    out_dir = os.path.join(PKG, "results", "extension", run_name)
    problems = preflight(PKG, out_dir)
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    os.makedirs(out_dir, exist_ok=True)
    prog = os.path.join(out_dir, "progress.jsonl")
    t0 = time.time()
    train, test = H.load("train"), H.load("test")
    coh = cohort(test)
    vec, clf = H.fit_classifier(train["hyp"], train["gold"], seed=0)
    table = H.plw_table(train["hyp"], train["gold"])
    append_progress(prog, {"step": "fitted", "cohort": len(coh), "s": round(time.time() - t0, 1)})
    rec = H.masking_experiment(vec, clf, table, coh, k=K)
    rec["majority_acc_cohort"] = float(coh["gold"].value_counts().max() / len(coh))
    give, control = set(rec["giveaway_words"]), set(rec["control_words"])
    secondary = {}
    for name, words in (("retrain_giveaway", give), ("retrain_control", control)):
        hyps = [H.mask(h, words) for h in train["hyp"]]
        v2, c2 = H.fit_classifier(hyps, train["gold"], seed=0)
        pred = H.predict(v2, c2, [H.mask(h, words) for h in coh["hyp"]])
        secondary[name] = float((pred == coh["gold"].to_numpy()).mean())
        append_progress(prog, {"step": name, "acc": secondary[name], "s": round(time.time() - t0, 1)})
    rec["secondary"] = secondary
    rec["cohort_n"], rec["seed"], rec["k"] = len(coh), SEED, K
    rec["seconds"] = round(time.time() - t0, 1)
    with open_new(os.path.join(out_dir, "primary.json")) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: v for k, v in rec.items() if not k.endswith("_words")}))


if __name__ == "__main__":
    main(*sys.argv[1:2])
