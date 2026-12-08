import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import hyponly as H  # noqa: E402
import run_extension as R  # noqa: E402


def test_tokenize_splits_contractions_and_period():
    assert H.tokenize("Nobody isn't here.") == "Nobody is n't here ."


def test_plw_counts_and_cleaning():
    t = H.plw_table(["a cat .", "a cat?", "a dog"], ["contradiction", "contradiction", "entailment"]).set_index("word")
    assert t.at["cat", "count"] == 2 and t.at["cat", "p_contradiction"] == 1.0
    assert t.at["a", "count"] == 3 and abs(t.at["a", "p_entailment"] - 1 / 3) < 1e-9


def test_mask_deletes_cleaned_forms_only():
    assert H.mask("Nobody is sleeping .", {"Nobody", "sleeping"}) == "is ."
    assert H.mask("A cat?", {"cat"}) == "A"


def test_giveaway_and_control_are_disjoint_and_frequency_matched():
    rows = []
    for i in range(6):
        rows.append({"word": f"g{i}", "count": 100 + i, "p_max": 0.9})
        rows.append({"word": f"c{i}", "count": 101 + i, "p_max": 0.4})
    t = pd.DataFrame(rows)
    give, ctrl = H.giveaway_and_control(t, k=3, min_count=50)
    assert give == ["g5", "g4", "g3"]
    assert len(set(ctrl)) == 3 and not set(ctrl) & set(give)


def test_paired_summary_and_mcnemar():
    gold = np.array(["e", "n", "c", "e"])
    s = H.paired_summary(gold, np.array(["e", "n", "c", "c"]), np.array(["e", "c", "c", "c"]))
    assert s["acc_a"] == 0.75 and s["acc_b"] == 0.5 and s["a_only"] == 1 and s["b_only"] == 0
    assert H.mcnemar_exact(0, 0) == 1.0
    assert H.mcnemar_exact(10, 0) < 0.01


def test_required_n():
    assert H.required_n(0.16, 0.05, 0.01) == int(np.ceil(1.96 ** 2 * (0.16 - 0.0025) / 0.0001))


def test_cohort_is_deterministic():
    df = pd.DataFrame({"x": range(100)})
    assert R.cohort(df, n=10, seed=1)["x"].tolist() == R.cohort(df, n=10, seed=1)["x"].tolist()


def test_preflight_refuses_without_seal(tmp_path):
    assert R.preflight(str(tmp_path), str(tmp_path / "out")) == ["no seal at results/freeze.json"]


def test_preflight_refuses_changed_file_and_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    out = tmp_path / "out"
    out.mkdir()
    (out / "primary.json").write_text("{}")
    probs = R.preflight(str(tmp_path), str(out))
    assert "changed: a.txt" in probs and any("exists" in p for p in probs)
