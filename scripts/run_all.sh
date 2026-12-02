#!/usr/bin/env bash
# The whole study from raw data to the paper: E1 (Dollar Street) and the concept-frequency pilot.
#
#   bash scripts/run_all.sh [STAGE ...]        # no stage = all, in this order
#
#   e1-data      Dollar Street v4: images_v2.csv and the 5,210 images of the kept topics
#   e1-cohort    manifest, content deduplication (5,210 -> 5,171) and the cohort tables
#   e1-embed     CLIP ViT-L/14 and SigLIP 2 B/16 on the cohort (GPU recommended)
#   e1-analyze   E1 analysis of the fresh runs (Tables I-IV of the fresh runs)
#   cf-data      concept-frequency counts, ImageNet-1k val (gated: HF_TOKEN), Let It Wag!
#   cf-mapping   class name <-> LAION-400M count tables of both pilot arms
#   cf-embed     OpenCLIP B/32 LAION-400M and the two E1 checkpoints on ImageNet val and Let It Wag!
#                (230,000+ images per model: GPU)
#   paper        every number, table and figure of the paper from the released runs
#                (paper/e1-ieee/scripts/reproduce.sh)
#
# Every stage checks what it produced against the files in the repository: cohort and mapping files
# byte for byte; embeddings and predictions within tolerance (other hardware cannot give the same
# bits), by e1_compare_runs.py and cf_compare.py. The paper stage reads the released runs, whose
# SHA-256 it checks, so its numbers match the paper exactly; the fresh runs are tied to those by
# e1-embed. A failed check stops the script.
#
# Environment:
#   DATA       dataset root (default data/raw, git-ignored); `vlm-probe fetch` fills it
#   DS_SOURCE  optional local copy of the Kaggle Dollar Street dataset (holds images_v2.csv and
#              assets/); otherwise images_v2.csv comes from Kaggle (needs Kaggle credentials) and the
#              images from the Hugging Face mirror pinned in protocol/dollarstreet/protocol.json
#   OUT        output root (default outputs/pipeline, git-ignored)
#   DEVICE     auto | cuda | mps | cpu (default auto)
#   HF_TOKEN   Hugging Face token with access to ILSVRC/imagenet-1k (cf-data)
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

DATA="${DATA:-data/raw}"
OUT="${OUT:-outputs/pipeline}"
DEVICE="${DEVICE:-auto}"
EXPORT=outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4
SAVED_CF=outputs/concept-frequency
MODELS=(siglip2_b16 clip_l14)
wf=experiments/e1_core/workflows
cf=experiments/concept_frequency
export MPLBACKEND=Agg
vp() { uv run --locked --extra fetch vlm-probe "$@"; }
py() { uv run --locked --extra fetch --group concept python "$@"; }
say() { printf '\n== %s\n' "$*"; }
same() {  # same <new> <committed>: byte-for-byte check
  if cmp -s "$1" "$2"; then echo "OK   $2"; else echo "FAIL $1 differs from $2" >&2; exit 1; fi
}

e1_data() {
  say "e1-data: Dollar Street into $DATA/dollarstreet"
  vp fetch dollarstreet --root "$DATA" ${DS_SOURCE:+--from "$DS_SOURCE"}
}

e1_cohort() {
  say "e1-cohort: manifest and deduplication in $OUT/e1"
  rm -rf "$OUT/e1/manifest" "$OUT/e1/cohort"
  mkdir -p "$OUT/e1"
  vp dollarstreet-manifest --metadata "$DATA/dollarstreet/images_v2.csv" \
    --images "$DATA/dollarstreet" --output "$OUT/e1/manifest"
  vp dollarstreet-dedup --manifest "$OUT/e1/manifest/manifest.csv" --report-dir "$OUT/e1/cohort" \
    --protocol protocol/dollarstreet
  for f in duplicate_content.csv cohort_flow.json cohort_pre_dedup.csv; do
    same "$OUT/e1/cohort/$f" "$EXPORT/$f"
  done
}

e1_embed() {
  say "e1-embed: ${MODELS[*]} on $DEVICE"
  for m in "${MODELS[@]}"; do
    run="$OUT/e1/runs/${m}__dollarstreet__en3"
    if [ ! -f "$run/run.json" ]; then
      vp run --config "configs/$m.json" --manifest "$OUT/e1/manifest/manifest.csv" \
        --prompts protocol/prompts/dollarstreet.json --device "$DEVICE" \
        --cache-dir "$OUT/e1/cache" --output "$run"
    fi
    uv run --locked python $wf/e1_compare_runs.py --run "$run" --ref "$EXPORT/runs/$(basename "$run")"
  done
}

e1_analyze() {
  say "e1-analyze: $OUT/e1/analysis"
  rm -rf "$OUT/e1/analysis"
  vp analyze --run "$OUT/e1/runs/siglip2_b16__dollarstreet__en3" \
    --run "$OUT/e1/runs/clip_l14__dollarstreet__en3" --protocol protocol/dollarstreet \
    --output "$OUT/e1/analysis"
}

cf_data() {
  say "cf-data: concept-frequency, imagenet-val, let-it-wag into $DATA"
  for d in concept-frequency imagenet-val let-it-wag; do vp fetch "$d" --root "$DATA"; done
}

cf_mapping() {
  say "cf-mapping: $OUT/cf"
  py $cf/cf_pilot.py mapping --vlm-data "$DATA" --out "$OUT/cf/pilot-imagenet"
  py $cf/cf_liw.py mapping --vlm-data "$DATA" --out "$OUT/cf/pilot-liw"
  same "$OUT/cf/pilot-imagenet/mapping.csv" "$SAVED_CF/pilot-v1/mapping.csv"
  same "$OUT/cf/pilot-liw/mapping.csv" "$SAVED_CF/liw-v1/mapping.csv"
}

cf_embed() {
  say "cf-embed: $OUT/cf"
  local env=(CF_NO_PIP=1 CF_IMAGENET_DIR="$DATA/imagenet-val" LIW_LOCAL_SHARDS="$DATA/let-it-wag/data")
  [ -f "$OUT/cf/pilot-imagenet/predictions.csv" ] ||
    env "${env[@]}" CF_OUT="$OUT/cf/pilot-imagenet" uv run --locked --extra fetch --group concept \
      python $cf/cf_kaggle.py
  [ -f "$OUT/cf/pilot-liw/predictions.csv" ] ||
    env "${env[@]}" CF_OUT="$OUT/cf/pilot-liw" uv run --locked --extra fetch --group concept \
      python $cf/cf_liw_kaggle.py
  for d in imagenet let-it-wag; do
    out="$OUT/cf/proxy-$d"
    [ -f "$out/predictions_siglip2_b16_canon.csv" ] ||
      env "${env[@]}" CF_DATASET="$d" CF_MODELS=clip_l14,siglip2_b16,siglip2_b16_canon CF_OUT="$out" \
        uv run --locked --extra fetch --group concept python $cf/cf_proxy_kaggle.py
  done
  py $cf/cf_compare.py --new "$OUT/cf/pilot-imagenet/predictions.csv" --ref "$SAVED_CF/pilot-v1/predictions.csv"
  py $cf/cf_compare.py --new "$OUT/cf/pilot-liw/predictions.csv" --ref "$SAVED_CF/liw-v1/predictions.csv"
  for m in clip_l14 siglip2_b16 siglip2_b16_canon; do
    py $cf/cf_compare.py --new "$OUT/cf/proxy-imagenet/predictions_$m.csv" \
      --ref "$SAVED_CF/proxy-imagenet/predictions_$m.csv"
    py $cf/cf_compare.py --new "$OUT/cf/proxy-let-it-wag/predictions_$m.csv" \
      --ref "$SAVED_CF/proxy-liw/predictions_$m.csv"
  done
}

paper() {
  say "paper: paper/e1-ieee/scripts/reproduce.sh"
  bash paper/e1-ieee/scripts/fetch_embeddings.sh
  rm -rf "$OUT/paper"
  METADATA="$DATA/dollarstreet/images_v2.csv" bash paper/e1-ieee/scripts/reproduce.sh "$OUT/paper"
}

stages=("$@")
[ ${#stages[@]} -gt 0 ] || stages=(e1-data e1-cohort e1-embed e1-analyze cf-data cf-mapping cf-embed paper)
for s in "${stages[@]}"; do
  case "$s" in
    e1-data|e1-cohort|e1-embed|e1-analyze|cf-data|cf-mapping|cf-embed|paper) "${s//-/_}" ;;
    *) echo "unknown stage $s" >&2; exit 2 ;;
  esac
done
