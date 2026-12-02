#!/usr/bin/env bash
# Post hoc "light source" check (paper Table IV, last row; label-audit report, section 4).
# Renames the prompt of class light_fixture from "light fixture" to the Dollar Street topic name
# "light source", re-encodes only those prompts with each run's own checkpoint (Hugging Face, CPU),
# reuses the saved image embeddings and reruns the E1 analysis on a protocol copy whose
# class_map.csv is the renamed one. protocol/dollarstreet is not modified.
#
#   experiments/e1_core/workflows/e1_light_source_rerun.sh <runs_dir> <out_dir>
#
# <runs_dir> holds siglip2_b16__dollarstreet__en3/ and clip_l14__dollarstreet__en3/ (with
# embeddings.npz). Writes <out_dir>/protocol/, <out_dir>/runs/, <out_dir>/analysis/ and
# <out_dir>/analyze.log. The committed result is outputs/e1-relabel-light-source/.
set -euo pipefail
runs="$1"
out="$2"
cmap=reports/2026-12-01__exploratory__e1-label-audit/class_map_light_source.csv
wf=experiments/e1_core/workflows
names="siglip2_b16__dollarstreet__en3 clip_l14__dollarstreet__en3"

for path in "$out/runs" "$out/analysis"; do
  if [ -e "$path" ]; then
    echo "$path exists; choose a new output folder or remove it first" >&2
    exit 1
  fi
done
rm -rf "$out/protocol"
mkdir -p "$out/protocol" "$out/runs"
cp -R protocol/dollarstreet protocol/prompts "$out/protocol/"
cp $cmap "$out/protocol/dollarstreet/class_map.csv"
for name in $names; do
  uv run --locked python $wf/e1_relabel_class.py --run "$runs/$name" \
    --class-map "$out/protocol/dollarstreet/class_map.csv" --output "$out/runs/$name"
done
MPLBACKEND=Agg uv run --locked vlm-probe analyze \
  --run "$out/runs/siglip2_b16__dollarstreet__en3" --run "$out/runs/clip_l14__dollarstreet__en3" \
  --protocol "$out/protocol/dollarstreet" --output "$out/analysis" > "$out/analyze.log"
echo "done: $out/analysis"
