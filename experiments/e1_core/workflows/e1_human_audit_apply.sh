#!/usr/bin/env bash
# Rerun E1 with the human-adjudicated label audit as the `audited` variant (paper Table IV audit
# rows, Supplement S1, and the e1-*.csv attachments). The protocol's own label_audit.csv is NOT
# modified: the analysis runs on a copy of protocol/ whose label_audit.csv is replaced by the final
# decisions, so the team's `audited` variant keeps meaning "metadata filter only".
#
#   experiments/e1_core/workflows/e1_human_audit_apply.sh <runs_dir> <out_dir>
#
# <runs_dir> holds siglip2_b16__dollarstreet__en3/ and clip_l14__dollarstreet__en3/ (with
# embeddings.npz). Writes <out_dir>/protocol/, <out_dir>/analysis/ and <out_dir>/analyze.log.
# The committed result is outputs/e1-audit/human/ (run order: SigLIP 2, then CLIP).
set -euo pipefail
runs="$1"
out="$2"
audit=reports/2026-12-01__exploratory__e1-label-audit/label_audit_human.csv
queue=outputs/e1-audit/draft2/reviewer_pack/queue.csv
wf=experiments/e1_core/workflows

if [ -e "$out/analysis" ]; then
  echo "$out/analysis exists; choose a new output folder or remove it first" >&2
  exit 1
fi
uv run --locked python $wf/e1_audit.py validate --queue $queue --audit $audit
rm -rf "$out/protocol"
mkdir -p "$out/protocol"
cp -R protocol/dollarstreet protocol/prompts "$out/protocol/"
cp $audit "$out/protocol/dollarstreet/label_audit.csv"
MPLBACKEND=Agg uv run --locked vlm-probe analyze \
  --run "$runs/siglip2_b16__dollarstreet__en3" --run "$runs/clip_l14__dollarstreet__en3" \
  --protocol "$out/protocol/dollarstreet" --output "$out/analysis" > "$out/analyze.log"
echo "done: $out/analysis"
