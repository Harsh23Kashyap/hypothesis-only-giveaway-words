"""Baseline on SNLI dev: Figure 3 lists, Figure 2 curve, majority and hypothesis-only accuracy."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
from prt.integrity import append_progress, open_new  # noqa: E402
import hyponly as H  # noqa: E402

OUT = os.path.join(PKG, "results", "baseline")


def main():
    if os.path.exists(os.path.join(OUT, "baseline.json")):
        sys.exit("results/baseline/baseline.json exists; refusing to overwrite")
    os.makedirs(OUT, exist_ok=True)
    prog = os.path.join(OUT, "progress.jsonl")
    t0 = time.time()
    dev = H.load("dev")
    train = H.load("train")
    append_progress(prog, {"step": "loaded", "dev": len(dev), "train": len(train), "s": round(time.time() - t0, 1)})
    table = H.plw_table(dev["hyp"], dev["gold"])
    fig3 = {l: H.top_words(table, l)[["word", "count", "p_" + l]].round(4).values.tolist() for l in H.LABELS}
    xs = [round(0.1 * i, 1) for i in range(11)]
    fig2 = H.figure2_curve(dev["hyp"], dev["gold"], table, xs)
    counts = dev["gold"].value_counts()
    majority = float(counts.max() / len(dev))
    vec, clf = H.fit_classifier(train["hyp"], train["gold"])
    append_progress(prog, {"step": "fitted", "features": len(vec.vocabulary_), "s": round(time.time() - t0, 1)})
    acc = float((H.predict(vec, clf, dev["hyp"]) == dev["gold"]).mean())
    rec = {
        "split": "dev", "n_dev": len(dev), "n_train": len(train), "label_counts": counts.to_dict(),
        "majority_label": counts.idxmax(), "majority_acc": majority, "hyp_only_acc": acc,
        "figure3": fig3, "figure2": {"x": xs, **fig2}, "seconds": round(time.time() - t0, 1),
    }
    with open_new(os.path.join(OUT, "baseline.json")) as f:
        json.dump(rec, f, indent=1)
    append_progress(prog, {"step": "done", "majority": majority, "acc": acc})
    print(json.dumps({k: rec[k] for k in ("n_dev", "majority_acc", "hyp_only_acc", "seconds")}))


if __name__ == "__main__":
    main()
