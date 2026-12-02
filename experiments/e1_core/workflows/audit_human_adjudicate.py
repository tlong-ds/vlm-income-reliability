"""Final label-audit decisions: VLM pre-screening, human decision on every flagged image.

Every image that at least one VLM reviewer flagged (flag_a or flag_b other than `ok`) was shown,
blind to income group and VLM flags, to a human reviewer, whose flag decides: exclude=1 unless
the human chose `ok`. Images that both VLM reviewers rated `ok` are kept (exclude=0). Flagged
images outside the human review (removed earlier by content deduplication) keep the VLM
consensus decision and are marked in the note; they are not in the analysed cohort.

    uv run --locked python experiments/e1_core/workflows/audit_human_adjudicate.py \
        --merged <audit>/merged.csv --human <audit>/human_review_flagged.csv \
        --reviewer Long --output <audit>/label_audit_human.csv
"""
import argparse
import csv
from pathlib import Path

FLAGS = ("ok", "mismatch", "ambiguous", "multi_topic", "unreadable")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--merged", type=Path, required=True)
    ap.add_argument("--human", type=Path, required=True)
    ap.add_argument("--reviewer", required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    with open(a.merged, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    with open(a.human, newline="", encoding="utf-8") as f:
        human = {r["id"]: r["flag"].strip() for r in csv.DictReader(f)}
    bad = {k: v for k, v in human.items() if v not in FLAGS}
    if bad:
        raise ValueError(f"Unknown or empty human flags: {list(bad.items())[:3]}")
    unknown = set(human) - {r["id"] for r in rows}
    if unknown:
        raise ValueError(f"Human review has IDs outside the audit scope: {sorted(unknown)[:3]}")
    counts = dict(kept_vlm_ok=0, human_ok=0, human_exclude=0, not_reviewed=0)
    for r in rows:
        flagged = r["flag_a"] != "ok" or r["flag_b"] != "ok"
        if not flagged:
            if r["id"] in human:
                raise ValueError(f"{r['id']}: reviewed by a human but not flagged by any VLM")
            r.update(human_flag="", exclude="0", note="vlm:both ok")
            counts["kept_vlm_ok"] += 1
        elif r["id"] in human:
            flag = human[r["id"]]
            r.update(human_flag=flag, exclude=str(int(flag != "ok")), note=f"human:{a.reviewer}")
            counts["human_ok" if flag == "ok" else "human_exclude"] += 1
        else:
            consensus = r["flag_a"] != "ok" and r["flag_b"] != "ok"
            r.update(human_flag="", exclude=str(int(consensus)),
                     note="not reviewed (removed by deduplication); vlm consensus")
            counts["not_reviewed"] += 1
    fields = ["id", "reviewer_a", "flag_a", "reviewer_b", "flag_b", "human_flag", "exclude", "note"]
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(counts, "->", a.output)


if __name__ == "__main__":
    main()
