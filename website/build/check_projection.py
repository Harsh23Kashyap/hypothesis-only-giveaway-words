"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    primary = json.load(open(os.path.join(PKG, "results/extension/run-1/primary.json")))
    baseline = json.load(open(os.path.join(PKG, "results/baseline/baseline.json")))
    if data["test_rows"] != primary["n"]:
        problems.append("test_rows differs")
    for k, v in data["accuracy_test"].items():
        if primary[k] != v:
            problems.append(f"accuracy_test.{k} differs")
    for k in ("giveaway_words", "control_words"):
        if data[k] != primary[k]:
            problems.append(f"{k} differs")
    fig = {label: [[r["word"], r["count"], r["p"]] for r in rows] for label, rows in data["figure3_dev"].items()}
    if fig != baseline["figure3"]:
        problems.append("figure3_dev differs")
    import hashlib
    for rel, digest in data["sources"].items():
        if hashlib.sha256(open(os.path.join(PKG, rel), "rb").read()).hexdigest() != digest:
            problems.append(f"{rel} changed since the build")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
