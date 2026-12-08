# Give-away words in hypothesis-only NLI

An independent study of "Hypothesis Only Baselines in Natural Language Inference" (Poliak, Naradowsky, Haldar, Rudinger and Van Durme, *SEM 2018); not affiliated with or endorsed by its authors.

## Question

The paper lists SNLI words whose label is nearly fixed by the word alone (Figure 3), such as "Nobody" for contradiction. How much of a hypothesis-only classifier's SNLI test accuracy depends on a short list of such words?

## Finding

On 6,500 SNLI test hypotheses (seed 20261206), a bag-of-words logistic regression trained on hypotheses only scored 59.66% (3,878 of 6,500) after we deleted 50 give-away words (train p(l given w) at least 0.6). The control deleted 50 frequency-matched words whose largest train p(l given w) is at most 0.45 and scored 65.55% (4,261 of 6,500) with the same model on the same rows. The paired difference is 5.89 points (95% interval 4.93 to 6.86; exact McNemar p = 8.2e-33 on 716 against 333 discordant rows). The sealed target, at least 2.0 points with p below 0.05, was met.

Unmasked accuracy on those rows was 66.18% (4,302 of 6,500) and the majority rate 33.97% (2,208 of 6,500). Refit on train without each list, the model scored 63.11% and 65.97%, a gap of 2.86 points, so the refit model recovers part of the signal from other words.

## What was reproduced, extended and built

- Reproduced (SNLI dev, 9,842 rows): the majority rate of 33.82%, all 30 Figure 3 SNLI words with the printed count and p(l given w), and the Figure 2 curve. A bag-of-words hypothesis-only model scored 67.27% on dev against the paper's InferSent 69.17, so it is a stand-in, not an exact match.
- Extended and measured: the give-away versus control deletion on the SNLI test cohort above, run once under a sealed protocol (PROTOCOL.md).
- The site (website/) shows the result, both 50-word lists and a word inspector over the 30 Figure 3 words, with an export of the chosen words and their provenance.

## Limits

- One dataset, one classifier family (not the paper's InferSent BiLSTM) and one list size of 50.
- The interval treats rows as independent, although SNLI has about three hypotheses per premise, so it is likely too narrow. No premise-clustered interval was computed.
- The paper does not measure word deletion, so this result does not contradict it.
- Novelty was not searched; Gururangan et al. (NAACL 2018) study similar artifacts.

## Run it

Python 3.13 with uv. The tests need no data:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The run scripts read the SNLI parquet files from a fixed local path set in src/hyponly.py (CACHE) and import seal and receipt helpers from a separate toolkit (prt) that is not part of this release. To rerun elsewhere, download the files named in environment/README.md, check their sha256 values, and change CACHE and the toolkit import; that edit breaks the seal recorded in results/freeze.json, so record it as an amendment. With both in place:

```
environment/.venv/bin/python scripts/run_extension.py run-2
environment/.venv/bin/python validate/validate_extension.py run-2 -
```

run_extension.py refuses to start if a sealed file changed and refuses to overwrite an existing run directory; the baseline script likewise refuses to overwrite results/baseline/. validate/compare_rerun.py compared the first run with the clean rerun field by field and wrote results/rerun.json; it refuses to write that file twice.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

SITE_BASE sets the base path (default "./").

## Evidence labels

Results carry the labels used in CLAIMS.md and claims.json: actual local execution (the baseline and the extension run), separately implemented local validation (22 of 22 checks, 5 of 5 planted corruptions rejected), clean rerun (21 of 21 compared fields equal), locally frozen (the protocol and limits) and unrun (work not done).

## Licenses and credits

Our code is MIT (LICENSE). SNLI 1.0 (Bowman et al., 2015) is CC BY-SA 4.0; the site shows single words and counts derived from it, no sentences. The authors' code has no license, so none of it is copied; the method was reimplemented. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
