# E1 · Reproducing the analysis on a CPU

Repeats the check of the RQ1 report `reports/2026-11-29__exploratory__e1-rq1/report.md` (section
"CPU reproduction") on another machine, on 02/12/2026.

## Compared against

- **Original:** `vlm-data/results/e1/c9bdfa100011/kaggle-v4/analysis/paired-clip-siglip2/` (`gaps.csv`,
  `summary.csv`, `groups.csv`, `exclusions.csv`, `fit.json`): 1,080 + 1,280 + 24 + 4 = 2,388 rows.
- **Runs:** `vlm-data/results/e1/c9bdfa100011/kaggle-v4/runs/{siglip2_b16,clip_l14}__dollarstreet__en3`,
  copied to the machine before reading. The SHA-256 of all 8 run files is in `verification.json`.
- **Protocol:** `protocol/dollarstreet` (Draft 2) in the repository. Same run order as the original:
  SigLIP 2, then CLIP.

## Command

```bash
uv run --locked python experiments/e1_core/workflows/e1_cpu_verify.py \
  --original outputs/e1-cpu-verification/original \
  --run outputs/e1-cpu-verification/original/runs/siglip2_b16__dollarstreet__en3 \
  --run outputs/e1-cpu-verification/original/runs/clip_l14__dollarstreet__en3 \
  --output outputs/e1-cpu-verification
```

The script calls `vlm-probe analyze` (output in `cpu/`, log in `analyze.log`) and compares every cell
with the original. Text cells must be equal; numeric cells may differ by at most `1e-10`.

## Environment

macOS arm64, Python 3.11.13, NumPy 2.4.6, SciPy 1.17.1. The analysis code (`src/`) is identical to
commit `722d8b1` used for the RQ1 report, working tree included.

## Results

| Check | Result |
|---|---|
| Both runs agree on the order of the 5,171 images, image SHA-256, labels, households, classes and prompts | Agree |
| The six protocol hashes in the original `fit.json` against the current protocol | All six match |
| Differing text cells | 0 |
| Numeric cells off by more than `1e-10` | **246** (156 in `gaps.csv`, 90 in `summary.csv`; 0 in `groups.csv` and `exclusions.csv`) |
| Largest absolute difference | **0.0001895903**: `gaps.csv`, CLIP, `all`, L2 against L4-test, MSP, upper CI bound of `risk_at_0.9` |
| Cells of the main L1 against L4-test comparison (accuracy, AUROC_f) | None differ |

The differing cells are AURC, AUGRC, AUROC_f and coverage/risk at a fixed retained share, mostly in
the secondary comparisons with L2 and L3. The largest AUROC_f difference is 2.3e-5. `diffs.csv` lists
every differing cell.

**Conclusion:** matches the RQ1 report exactly: the same 246 cells, the same largest cell, the same
value 0.0001895903. The RQ1–RQ3 conclusions do not change.

The protocol hashes were checked on 02/12/2026. Since 03/12/2026 `class_map.csv` and `protocol.json`
carry a recorded text revision (the `reason` column translated into English); `e1_cpu_verify.py`
counts those two files as matching when the decision columns are unchanged
([protocol README](../../protocol/README.md#hashes-and-revisions-of-the-class-map)).

## About the files

`original/` (the copy of the original Drive files, both runs included) exists only on the machine
that ran the check and was not uploaded back to Drive. Paths in `cpu/fit.json` were changed to paths
relative to the repository root.
