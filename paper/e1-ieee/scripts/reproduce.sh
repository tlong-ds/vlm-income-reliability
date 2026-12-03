#!/usr/bin/env bash
# Rerun every E1 number, table and figure of the paper and supplement on CPU from the saved runs,
# then compare the results with the files committed in the repository.
#
#   bash paper/e1-ieee/scripts/reproduce.sh [OUT]
#
# OUT (default outputs/paper-repro, git-ignored) must not exist. Logs go to OUT/logs/.
# Environment variables:
#   RUNS      folder holding siglip2_b16__dollarstreet__en3/ and clip_l14__dollarstreet__en3/
#             (embeddings.npz, run.json, predictions.csv, metrics.json); the SHA-256 of every file is
#             checked first. Default: outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs
#             The embeddings.npz files are not in git: fetch_embeddings.sh downloads them from the
#             GitHub release e1-embeddings-v1 (provenance in EMBEDDINGS.md next to the runs).
#   METADATA  Dollar Street images_v2.csv for the RQ3 cohort reconciliation and the deduplication
#             check (steps 4 and 14 are skipped if absent). Default: data/raw/dollarstreet/images_v2.csv
#   PREVIEWS  audit preview images for Fig. 1 (only Fig. 1 is skipped if absent).
#             Default: outputs/e1-audit/draft2/reviewer_pack/images
#   SKIP_HF=1 skip steps 9 and 10, which re-encode prompts with the Hugging Face checkpoints
#             (downloaded on first use; set HF_HUB_OFFLINE=1 to use only the local cache).
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$root"

OUT="${1:-outputs/paper-repro}"
RUNS="${RUNS:-outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs}"
METADATA="${METADATA:-data/raw/dollarstreet/images_v2.csv}"
PREVIEWS="${PREVIEWS:-outputs/e1-audit/draft2/reviewer_pack/images}"
EXPORT=outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4
KAGGLE="$EXPORT/analysis/paired-clip-siglip2"  # exported tables the RQ2 and RQ3 reports were built from
SG="$RUNS/siglip2_b16__dollarstreet__en3"
CL="$RUNS/clip_l14__dollarstreet__en3"
wf=experiments/e1_core/workflows
cf=experiments/concept_frequency
here=paper/e1-ieee/scripts
export MPLBACKEND=Agg

if [ -e "$OUT" ]; then
  echo "$OUT exists; pass a new output folder" >&2
  exit 1
fi
for run in "$SG" "$CL"; do
  if [ ! -f "$run/embeddings.npz" ]; then
    echo "$run/embeddings.npz is missing; get both files with: bash $here/fetch_embeddings.sh $RUNS" >&2
    exit 1
  fi
done
mkdir -p "$OUT/logs"
started=$(date +%s)

run() {  # run <log name> <command...>: quiet on success, tail of the log on failure
  local log="$OUT/logs/$1.log"
  shift
  if ! "$@" > "$log" 2>&1; then
    echo "FAILED. Last lines of $log:" >&2
    tail -20 "$log" >&2
    exit 1
  fi
}
step() { printf '%-58s' "$1"; }
done_() { echo "done ($(( $(date +%s) - started ))s)"; }
skip() { echo "skipped: $1"; }

step "0  inputs: SHA-256 of both saved runs"
run 00_check_runs uv run --locked python $here/compare_outputs.py check-runs "$RUNS"; done_

step "1  E1 analysis, Tables I-IV (vlm-probe analyze)"
run 01_analysis uv run --locked vlm-probe analyze --run "$SG" --run "$CL" \
  --protocol protocol/dollarstreet --output "$OUT/analysis"; done_

step "2  human label audit (Table IV audit rows, S1)"
run 02_human $wf/e1_human_audit_apply.sh "$RUNS" "$OUT/human"; done_

step "3  RQ2 threshold transfer (Table III, matched coverage)"
run 03_rq2 uv run --locked python $wf/e1_abstention_threshold_transfer.py \
  --analysis-dir "$KAGGLE" --out-dir "$OUT/rq2"; done_

step "4  RQ3 cohort and sensitivity tables"
if [ -f "$METADATA" ]; then
  run 04_rq3 uv run --locked python $wf/sensitivity_analysis.py --analysis-dir "$KAGGLE" \
    --metadata "$METADATA" --clip-run "$CL" --siglip-run "$SG" --out-dir "$OUT/rq3"; done_
else
  skip "$METADATA not found"
fi

step "5  E-AURC decomposition"
run 05_eaurc uv run --locked python $wf/e1_eaurc.py --run "$SG" --run "$CL" --output "$OUT/eaurc"; done_

step "6  bootstrap with refitted temperature and threshold"
run 06_calibration uv run --locked python $wf/e1_calibration_bootstrap.py --run "$SG" --run "$CL" \
  --fixed outputs/e1-cpu-verification/cpu/gaps.csv --output "$OUT/calibration"; done_

step "7  continuous income (Fig. 5)"
run 07_income uv run --locked python $wf/e1_income_continuous.py --run "$SG" --run "$CL" \
  --output "$OUT/income"; done_

step "8  leave one class out (Table IV, no light fixture)"
run 08_dropout uv run --locked python $wf/e1_class_dropout.py --run "$SG" --run "$CL" \
  --output "$OUT/class_dropout.csv"; done_

if [ "${SKIP_HF:-0}" = 1 ]; then
  step "9  supplement checks"; skip "SKIP_HF=1"
  step "10 light source prompt"; skip "SKIP_HF=1"
else
  step "9  supplement checks (S1, S2, leave one household)"
  run 09_supplement uv run --locked python $here/supplement_checks.py --runs "$RUNS" \
    --audit reports/2026-12-01__exploratory__e1-label-audit/label_audit_human.csv \
    --output "$OUT/supplement_checks.json"; done_
  step "10 light source prompt (Table IV, last row)"
  run 10_light_source $wf/e1_light_source_rerun.sh "$RUNS" "$OUT/light-source"; done_
fi

if [ -d "$PREVIEWS" ]; then
  step "11 figures 1, 3, 4, 5"
  run 11_figures uv run --locked python $here/make_figures.py --runs "$RUNS" --previews "$PREVIEWS" \
    --bins "$OUT/income/bins.csv" --out "$OUT/figures"; done_
else
  step "11 figures 3, 4, 5 (Fig. 1: $PREVIEWS not found)"
  run 11_figures uv run --locked python $here/make_figures.py --runs "$RUNS" \
    --bins "$OUT/income/bins.csv" --out "$OUT/figures"; done_
fi

step "12 concept frequency (separate study, not in the paper)"
run 12_cf_pilot uv run --locked --group concept python $cf/cf_pilot.py analyze \
  --out outputs/concept-frequency/pilot-v1 --report "$OUT/cf/pilot"
run 12_cf_liw uv run --locked --group concept python $cf/cf_liw.py analyze \
  --out outputs/concept-frequency/liw-v1 \
  --imagenet reports/2026-12-01__exploratory__concept-frequency-pilot/analysis --report "$OUT/cf/liw"
run 12_cf_proxy uv run --locked --group concept python $cf/cf_proxy.py \
  --imagenet outputs/concept-frequency/proxy-imagenet \
  --imagenet-mapping outputs/concept-frequency/pilot-v1/mapping.csv \
  --imagenet-openclip outputs/concept-frequency/pilot-v1/predictions.csv \
  --liw outputs/concept-frequency/proxy-liw \
  --liw-mapping outputs/concept-frequency/liw-v1/mapping.csv \
  --liw-openclip outputs/concept-frequency/liw-v1/predictions.csv --report "$OUT/cf/proxy"; done_

step "13 numbers quoted in the paper text"
run 13_paper_facts uv run --locked python $here/paper_facts.py --runs "$RUNS" \
  --output "$OUT/paper_facts.json"; done_

step "14 cohort deduplication (5,210 -> 5,171 images)"
if [ -f "$METADATA" ]; then
  run 14_dedup uv run --locked python $wf/e1_dedup_check.py --metadata "$METADATA" \
    --run "$SG/run.json" --output "$OUT/dedup"; done_
else
  skip "$METADATA not found"
fi

echo
uv run --locked python $here/compare_outputs.py compare "$OUT"
