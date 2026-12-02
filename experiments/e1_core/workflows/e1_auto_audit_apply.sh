#!/usr/bin/env bash
# Merge the two automated reviews, apply both fixed rules and rerun E1 with each rule as a
# sensitivity variant. The protocol's own label_audit.csv is NOT modified: each rule runs on a
# temporary copy of protocol/ so the team's `audited` variant keeps meaning "metadata filter only".
#
#   experiments/e1_core/workflows/e1_auto_audit_apply.sh <runs_dir> <audit_dir>
# <audit_dir> must contain review_qwen2.5-vl-7b.csv and review_internvl3-8b.csv.
set -euo pipefail
runs="$1"
audit="$2"
queue=outputs/e1-audit/draft2/reviewer_pack/queue.csv
scope=outputs/e1-audit/draft2/scope.csv
wf=experiments/e1_core/workflows

rm -f "$audit/merged.csv" "$audit"/label_audit_*.csv
uv run --locked python $wf/e1_audit.py merge --queue $queue \
  --review-a "$audit/review_qwen2.5-vl-7b.csv" --review-b "$audit/review_internvl3-8b.csv" \
  --reviewer-a qwen2.5-vl-7b --reviewer-b internvl3-8b --output "$audit/merged.csv"
uv run --locked python $wf/audit_summary.py --audit "$audit/merged.csv" --scope $scope \
  > "$audit/agreement.csv"
cat "$audit/agreement.csv"

for rule in consensus any; do
  uv run --locked python $wf/audit_auto_adjudicate.py --merged "$audit/merged.csv" --rule $rule \
    --output "$audit/label_audit_$rule.csv"
  uv run --locked python $wf/e1_audit.py validate --queue $queue --audit "$audit/label_audit_$rule.csv"
  tmp="$audit/protocol_$rule"
  rm -rf "$tmp" "$audit/analysis_$rule"
  mkdir -p "$tmp"
  cp -R protocol/dollarstreet protocol/prompts "$tmp/"
  cp "$audit/label_audit_$rule.csv" "$tmp/dollarstreet/label_audit.csv"
  MPLBACKEND=Agg uv run --locked vlm-probe analyze \
    --run "$runs/siglip2_b16__dollarstreet__en3" --run "$runs/clip_l14__dollarstreet__en3" \
    --protocol "$tmp/dollarstreet" --output "$audit/analysis_$rule" > /dev/null
done
echo "done: $audit/analysis_consensus, $audit/analysis_any"
