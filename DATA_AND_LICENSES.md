# Data and licenses

| Item | Source | Version | License | How it is used here |
|---|---|---|---|---|
| SNLI 1.0 (Bowman et al., 2015) | https://huggingface.co/datasets/stanfordnlp/snli (parquet export) | train sha256 ef9a7b25d97390a62aeda7abe26aec8640600f50b818eaeb9107097d60ac6620; validation sha256 00f5ed8deaed007fef3022f0215b287efbab815b1bb31ac3f3ff4f4129d41ffe; test sha256 4696deda851c4d2385f26b58f2e13f9ed9f08ea7b42a3f4c2b97a9d08448878c | CC BY-SA 4.0 | Train, dev and test hypotheses for the baseline and the extension. The files are not shipped. The site and results/ hold single words, counts and accuracies derived from SNLI, no sentences. |
| Poliak et al., *SEM 2018 paper | https://aclanthology.org/S18-2023.pdf | sha256 b8a51ad4410502657ba24da870cd7803cfb882aa180180b7bd71851cc07f939c | ACL Anthology open access | Method, Table 2, Figures 2 and 3. The PDF is not shipped. |
| hypothesis-only-NLI code | https://github.com/azpoliak/hypothesis-only-NLI | commit b045230437b5ba74b9928ca2bac5e21ae57876b9 | no license file | Read only to learn the preprocessing and the p(l given w) analysis. Nothing is copied; src/hyponly.py reimplements the mechanism. |
| Our code and results | this repository | | MIT (LICENSE) | src/, scripts/, tests/, validate/, website/ source |

Python dependencies (pinned in environment/pyproject.toml and environment/uv.lock): numpy 2.3.5 (BSD-3-Clause), pandas 2.3.3 (BSD-3-Clause), pyarrow 22.0.0 (Apache-2.0), scipy 1.16.3 (BSD-3-Clause), scikit-learn 1.7.2 (BSD-3-Clause), nltk 3.9.2 (Apache-2.0), pytest 8.4.2 (MIT). Site build: Vite and TypeScript (MIT), pinned in website/package-lock.json.

None of these licenses requires our code to use a license other than MIT. Results derived from SNLI are shared under CC BY-SA 4.0 terms with attribution to Bowman et al. (2015).
