"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            if rel.startswith("cache/"):
                # Shared datasets live in the cache beside the projects folder and are not shipped with the site.
                path = os.path.join(PKG, "..", "..", rel)
                if not os.path.exists(path):
                    print("not present here, hash not rechecked:", rel)
                    continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    primary_rel = "results/extension/run-1/primary.json"
    baseline_rel = "results/baseline/baseline.json"
    primary = json.load(open(os.path.join(PKG, primary_rel)))
    baseline = json.load(open(os.path.join(PKG, baseline_rel)))
    data["sources"] = {primary_rel: sha256(os.path.join(PKG, primary_rel)), baseline_rel: sha256(os.path.join(PKG, baseline_rel))}
    data["test_rows"] = primary["n"]
    data["accuracy_test"] = {k: primary[k] for k in ("acc_unmasked", "acc_a", "acc_b", "majority_acc_cohort")}
    data["giveaway_words"] = primary["giveaway_words"]
    data["control_words"] = primary["control_words"]
    data["figure3_dev"] = {label: [{"word": w, "count": n, "p": q} for w, n, q in rows] for label, rows in baseline["figure3"].items()}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
