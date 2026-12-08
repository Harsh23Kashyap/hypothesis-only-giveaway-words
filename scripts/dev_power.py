"""Discriminating-power check on SNLI dev before the seal: masking difference and cohort size."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
from prt.integrity import open_new  # noqa: E402
import hyponly as H  # noqa: E402

OUT = os.path.join(PKG, "results", "dev-power", "dev_power.json")


def main():
    if os.path.exists(OUT):
        sys.exit("dev_power.json exists; refusing to overwrite")
    train, dev = H.load("train"), H.load("dev")
    vec, clf = H.fit_classifier(train["hyp"], train["gold"])
    table = H.plw_table(train["hyp"], train["gold"])
    rec = H.masking_experiment(vec, clf, table, dev)
    disc = (rec["a_only"] + rec["b_only"]) / rec["n"]
    rec["discordant_rate"] = disc
    rec["required_n_halfwidth_0.01"] = H.required_n(disc, rec["diff"], 0.01)
    with open_new(OUT) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: v for k, v in rec.items() if not k.endswith("_words")}))


if __name__ == "__main__":
    main()
