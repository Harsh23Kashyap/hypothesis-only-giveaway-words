"""Check a downloaded word card against the site's data file: sha256, claim ids and every word record."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no data.json next to the site")


def main(card_path):
    card = json.load(open(card_path))
    data = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data file does not match its own sha256")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("card data_sha256 differs from the data file")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= ids:
        problems.append("claim ids missing or unknown")
    rows = {r["word"]: (label, r) for label, rs in data["figure3_dev"].items() for r in rs}
    words = card.get("words") or []
    if len(words) != 2:
        problems.append("a card holds exactly two words")
    for w in words:
        if w.get("word") not in rows:
            problems.append(f"{w.get('word')} is not a Figure 3 word")
            continue
        label, r = rows[w["word"]]
        listed = "give-away" if w["word"] in data["giveaway_words"] else "control" if w["word"] in data["control_words"] else "neither"
        if (w.get("label"), w.get("dev_count"), w.get("p"), w.get("list")) != (label, r["count"], r["p"], listed):
            problems.append(f"{w['word']} record differs from the data file")
    for p in problems:
        print("FAIL", p)
    print("word card check", "FAIL" if problems else "PASS", f"({len(words)} words)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
