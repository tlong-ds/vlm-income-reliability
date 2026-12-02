# E1 label audit · Quick guide

> **The 03/12 submission used an automatic label audit**; see the last section. The human review
> procedure below is kept for re-checks or later rounds.

The `draft2` set has 1,101 images: 415 from L1 and 686 from L4-test. The order is shuffled and
reviewers see no income group, household or model prediction. With the keyboard-driven review page,
each reviewer needs about 1–1.5 hours.

## Reviewers

1. Unzip `reviewer_pack` and open `review.html` in Chrome or Safari. The page runs offline, with no
   network or server.
2. Enter your name and review with the rubric shown on the page. Keys `1`–`5` choose a flag and move
   to the next image, `N` writes a note, `U` goes to the next unreviewed image, `Z` shows the image
   at full size.
3. Progress is saved in the browser. Click **Export CSV** (`⌘/Ctrl S`) about every 200 images to keep
   a copy.
4. When done, export `review_<name>.csv` and send it to the coordinator. Do not discuss flags with
   the other reviewer before the merge.

## Merge and rerun (coordinator)

From the repository root:

```bash
audit=outputs/e1-audit/draft2
uv run --locked python experiments/e1_core/workflows/e1_audit.py merge \
  --queue $audit/reviewer_pack/queue.csv \
  --review-a $audit/review_Trang.csv --review-b $audit/review_Hoà.csv \
  --output $audit/proposed_label_audit.csv
```

Open `proposed_label_audit.csv`. For the rows whose `exclude` is still empty, both reviewers look
again together and fill in `0` (keep the image) or `1` (exclude it), with the reason in `note`. Then:

```bash
uv run --locked python experiments/e1_core/workflows/e1_audit.py validate \
  --queue $audit/reviewer_pack/queue.csv --audit $audit/proposed_label_audit.csv
cp $audit/proposed_label_audit.csv protocol/dollarstreet/label_audit.csv
runs=outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs
MPLBACKEND=Agg uv run --locked vlm-probe analyze \
  --run "$runs/siglip2_b16__dollarstreet__en3" --run "$runs/clip_l14__dollarstreet__en3" \
  --protocol protocol/dollarstreet --output outputs/e1-analysis-audited
```

`analyze` takes about a minute on a CPU. The `audited` variant then excludes both images flagged
`multi_topic` and images with `exclude=1`. Record the number reviewed, the flag distribution per
group, the agreement rate and Cohen's κ in section 6 of the
[synthesis report](../../../reports/2026-12-01__exploratory__e1-synthesis/report.md).

The review page is rebuilt with
`uv run --locked python experiments/e1_core/workflows/audit_review_page.py <reviewer_pack>`.

## Automatic label audit (03/12 submission)

[`e1_auto_audit_kaggle.py`](e1_auto_audit_kaggle.py) runs on a Kaggle GPU, in the private notebook
`ltl1603/e1-auto-label-audit`. The script rebuilds exactly the 1,101 IDs of the `draft2` set from the
HF mirror pinned in the protocol (the hash of the ID list must match `scope.csv`). Two VLMs from
families other than CLIP and SigLIP, Qwen2.5-VL-7B (A) and InternVL3-8B (B), review each image with
the rubric above. Neither sees the income group, household or E1 model predictions. The output
`review_<model>.csv` has the same format as a human review.

The adjudication rule was fixed before looking at the results
([`audit_auto_adjudicate.py`](audit_auto_adjudicate.py)): `consensus` (main) excludes an image when
both models give a flag other than `ok`; `any` (sensitivity) excludes it when at least one does.

```bash
audit=outputs/e1-audit/auto
uv run --locked python experiments/e1_core/workflows/e1_audit.py merge \
  --queue outputs/e1-audit/draft2/reviewer_pack/queue.csv \
  --review-a $audit/review_qwen2.5-vl-7b.csv --review-b $audit/review_internvl3-8b.csv \
  --reviewer-a qwen2.5-vl-7b --reviewer-b internvl3-8b --output $audit/merged.csv
uv run --locked python experiments/e1_core/workflows/audit_auto_adjudicate.py \
  --merged $audit/merged.csv --rule consensus --output $audit/label_audit_consensus.csv
```

Then run `validate`, copy the file to `protocol/dollarstreet/label_audit.csv` and run `analyze` as
above. When reporting, state that this is an automatic audit, with the flag rates per group and the
results of both rules.
