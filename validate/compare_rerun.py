"""Compare a clean rerun's primary.json with run-1 under the PROTOCOL.md rerun rule (exact match)."""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDED = ["seconds"]


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        else:
            out[key] = v
    return out


def main(original, rerun, command):
    paths = [os.path.join(PKG, "results", "extension", r, "primary.json") for r in (original, rerun)]
    a, b = (flatten(json.load(open(p))) for p in paths)
    fields = sorted(k for k in set(a) | set(b) if k not in EXCLUDED)
    diffs = [{"field": k, "run-1": a.get(k), "rerun": b.get(k)} for k in fields if a.get(k) != b.get(k)]
    rec = {
        "label": "clean rerun",
        "environment": "same locked uv environment (environment/uv.lock, Python 3.13.14), no rebuild; python -B -I with PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX in /tmp, so no bytecode is read or written in the package; new run directory",
        "commands": [command],
        "inputs": {os.path.relpath(p, PKG): hashlib.sha256(open(p, "rb").read()).hexdigest() for p in paths},
        "compared": fields,
        "excluded_fields": EXCLUDED,
        "tolerances": {"all compared fields": "exact equality (PROTOCOL.md rerun tolerance, same machine)"},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print("matched", rec["matched"], "fields", len(fields), "differences", len(diffs))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
