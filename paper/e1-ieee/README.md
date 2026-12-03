# E1 · IEEE paper (5 pages, two columns)

[`main.pdf`](main.pdf) presents E1 as exploratory under [protocol Draft 2](../../protocol/dollarstreet/protocol.json)
and cites this repository. It comes with [`supplement.pdf`](supplement.pdf): the sensitivity tables and
embedded CSV, JSON and Markdown files. Open the **Attachments** tab of the PDF
reader to save them. The [synthesis report](../../reports/2026-12-01__exploratory__e1-synthesis/report.md)
links to the detailed results.

## Reproduction

Every number, table and figure of the paper and supplement is recomputed on a CPU from the two saved Kaggle v4
runs and compared with the committed files. From the repository root:

```bash
uv sync --locked --group concept
bash paper/e1-ieee/scripts/fetch_embeddings.sh             # the two embeddings.npz from the GitHub release, SHA-256 checked
HF_HUB_OFFLINE=1 bash paper/e1-ieee/scripts/reproduce.sh   # output: outputs/paper-repro/ (git-ignored)
```

`reproduce.sh` checks the SHA-256 of both runs, runs the 14 steps below (logs in `outputs/paper-repro/logs/`) and
then calls [`compare_outputs.py`](scripts/compare_outputs.py). Text cells must be equal, numeric cells may differ
by at most `1e-10`, generated Markdown must be identical and PNG figures identical pixel for pixel. A run on
02/12/2026 on an M1 Pro matched every file in about **8 minutes**. Drop `HF_HUB_OFFLINE=1` if the two checkpoints
are not yet in the Hugging Face cache.

### Inputs not in git

| Input | Default location | Where to get it |
|---|---|---|
| `embeddings.npz` of both runs (15 MB each) | `outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs/<run>/` (the other run files are in git) | GitHub release [`e1-embeddings-v1`](https://github.com/tlong-ds/vlm-cultural-reliability/releases/tag/e1-embeddings-v1), downloaded by [`fetch_embeddings.sh`](scripts/fetch_embeddings.sh). Provenance (Kaggle notebook, commit, checkpoint, data, format, CC BY-SA 4.0 licence): [`EMBEDDINGS.md`](../../outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/EMBEDDINGS.md). SHA-256 in [`verification.json`](../../outputs/e1-cpu-verification/verification.json). Set `RUNS=<folder>` if stored elsewhere |
| Checkpoints `openai/clip-vit-large-patch14` @ `32bd6428`, `google/siglip2-base-patch16-224` @ `75de2d55` | Hugging Face cache | Downloaded on first use. Only steps 9–10 need them; set `SKIP_HF=1` to skip |
| Dollar Street `images_v2.csv` | `data/raw/dollarstreet/images_v2.csv` | SHA-256 in `protocol.json`. Only steps 4 and 14 need it; without it they are skipped |
| Preview images of the audit set (Fig. 1) | `outputs/e1-audit/draft2/reviewer_pack/images/` | `experiments/e1_core/workflows/e1_audit.py prepare`. Without them step 11 skips only Fig. 1 |

Inference that creates the embeddings is not part of `reproduce.sh`: `bash scripts/run_all.sh` runs it from the raw
data and checks it against the two released runs within tolerance. The VLM label screening and the human
adjudication are not rerun; their outputs are in `outputs/e1-audit/` and the label-audit report.

Content deduplication (5,210 → 5,171 images) ran in the Kaggle notebook `ltl1603/dollar-street-e1` version 4, right
after the manifest was built. Its code is `remove_duplicate_content` in `src/vlm_probe/datasets/dollarstreet.py`
(command `vlm-probe dollarstreet-dedup`, stage `e1-cohort` of `scripts/run_all.sh`). Rule: if several images share
a SHA-256 and the same household and label, keep the smallest ID; if they differ in household or label, drop the
whole group. Step 14 rebuilds the 5,210-row manifest from `images_v2.csv` and applies this function to recreate
`duplicate_content.csv`, `cohort_flow.json` and `cohort_pre_dedup.csv`. The hashes of the 39 removed images come
from `duplicate_content.csv` itself, since their files are not in the runs. The hashes of the 12 duplicates are
checked against the hashes of the kept images in `run.json`.

### Source of each item in the paper

| Item | Step of `reproduce.sh` | Committed file |
|---|---|---|
| Table I (images, households, classes, errors), Table II, the RQ1 numbers (L2, L3, entropy, margin, PID, agreement, AUGRC), Table IV rows 1–4 | 1 `vlm-probe analyze` | `outputs/e1-cpu-verification/cpu/` (Kaggle copy: `outputs/kaggle-e1-clip-saved/.../analysis/paired-clip-siglip2/`) |
| Table IV audit rows, accuracy after the audit, S1 support after the audit, the embedded `e1-*.csv` files | 2 [`e1_human_audit_apply.sh`](../../experiments/e1_core/workflows/e1_human_audit_apply.sh) | `outputs/e1-audit/human/analysis/` |
| Table III's three thresholds, risk at matched coverage (paper and S1) | 3 `e1_abstention_threshold_transfer.py` | `reports/2026-12-01__exploratory__e1-rq4/analysis/` |
| Cohort reconciliation, effect of the metadata filter, support per class | 4 `sensitivity_analysis.py` | `reports/2026-11-30__exploratory__e1-rq3/analysis/` |
| E-AURC 40% and 45% | 5 `e1_eaurc.py` | `reports/2026-12-02__exploratory__e1-eaurc/eaurc.csv` |
| CIs with refitted temperature and threshold ("at most 17%", Table S4) | 6 `e1_calibration_bootstrap.py` | `reports/2026-12-02__exploratory__e1-calibration-bootstrap/` |
| Continuous income, Fig. 5 | 7 `e1_income_continuous.py` | `reports/2026-12-01__exploratory__e1-income-continuous/` |
| Table IV row "No light fixture", range when dropping each class | 8 `e1_class_dropout.py` | `reports/2026-12-01__exploratory__e1-label-audit/class_dropout.csv` |
| S1 original threshold kept after the audit, S2 class support and prompt full stop, range when dropping each household, 36–37% of bootstrap draws | 9 [`supplement_checks.py`](scripts/supplement_checks.py) | [`supplement_checks.json`](supplement_checks.json) |
| Table IV row "Light source" prompt, L4-test accuracy down 3 and 7 points | 10 [`e1_light_source_rerun.sh`](../../experiments/e1_core/workflows/e1_light_source_rerun.sh) | `outputs/e1-relabel-light-source/` |
| Fig. 1, 3, 4, 5 | 11 [`make_figures.py`](scripts/make_figures.py) | `figures/*.png` (Fig. 2 is `figures/fig_protocol.tikz`) |
| Concept-frequency reports (a separate study, not in the paper or supplement) | 12 `cf_pilot.py`, `cf_liw.py`, `cf_proxy.py` | `reports/2026-12-0{1,2}__exploratory__concept-frequency-*/analysis/` |
| Numbers in the text: countries (Table I), per-class accuracy, confusion pairs, errors with MSP > 0.9 (6–11 times), risk 12–14 times higher, CLIP answers and errors at the main threshold (541/678 with 6, 191/415 with 30), the 3,805 pooled images, images removed by the metadata filter, errors among images excluded by the audit, spot checks 2/12 and 0/27, and Supplement Table S3 (correct predictions and errors kept at the main threshold; accepted L1 errors predicted as cooking pot or stove, 23/30 and 16/32) | 13 [`paper_facts.py`](scripts/paper_facts.py) | [`paper_facts.json`](paper_facts.json) |
| Cohort 5,210 → 5,171 images (12 duplicates, 27 with conflicting metadata) | 14 [`e1_dedup_check.py`](../../experiments/e1_core/workflows/e1_dedup_check.py) | `outputs/kaggle-e1-clip-saved/.../kaggle-v4/{duplicate_content.csv,cohort_flow.json,cohort_pre_dedup.csv}` |

Each step runs alone with the same command as in `reproduce.sh`. Without `--out-dir`, the scripts of steps 3 and 4
overwrite their report folder; pass a new folder to only check.

The released runs recorded the SHA-256 of `class_map.csv` before its `reason` column was translated into English
(03/12/2026). The protocol keeps that hash in `class_map_revisions` with the hash of the unchanged decision
columns, so every step still accepts the runs ([protocol README](../../protocol/README.md#hashes-and-revisions-of-the-class-map)).

### Building the PDFs

```bash
cd paper/e1-ieee && latexmk -pdf main.tex supplement.tex
```

`supplement.tex` embeds many of the files above (listed at the end of the PDF) from their repository paths, so
rebuild it after updating them.

The scholarly references in `ref.bib` were checked against the publisher's or arXiv page. Venue names use IEEE
abbreviations; author lists longer than six names print as "et al." (`IEEEtranBSTCTL` in `ref.bib`).
