"""Descriptive numbers quoted in the E1 paper text that are not rows of an analysis table.

Variant `all`, MSP with the temperature fitted on L4-dev, thresholds from L4-calib, as in
`vlm-probe analyze`. Writes one JSON file; each key names the paper passage it supports.

    uv run --locked python paper/e1-ieee/scripts/paper_facts.py \
        --runs outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs \
        --output paper/e1-ieee/paper_facts.json
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from vlm_probe.analysis import fit, load_protocol, prepare, read_csv, selections
from vlm_probe.e1 import CLIP, RUNS, SIGLIP
from vlm_probe.reliability import at_threshold
from vlm_probe.run import load_run

GROUPS = {"L1": "L1", "L2": "L2", "L3": "L3", "dev": "L4-dev", "calib": "L4-calib", "L4": "L4-test"}
AUDIT = Path("reports/2026-12-01__exploratory__e1-label-audit")
SPOTCHECK = Path("outputs/e1-audit/spotcheck")
SCREENERS = Path("outputs/e1-audit/auto")


def share(part, whole):
    return {"count": int(part), "of": int(whole), "share": float(part / whole) if whole else None}


def model_facts(run_dir, protocol, human):
    d = prepare(load_run(run_dir), protocol)
    a = protocol["analysis"]
    sel = selections(d, a, "all")
    m = fit(d, sel, a)
    msp, ok, y = m["scores"]["msp"], d["correct"], d["labels"]
    names = d["run"].class_ids
    pred = d["logits"].argmax(axis=1)
    country = np.array(d["run"].extra["country"])
    l1, l4 = sel["L1"], sel["L4"]
    threshold = m["thresholds"]["msp"]["coverage_0.8"]

    cohort = {GROUPS[g]: {"images": len(idx), "households": len(set(d["household"][idx])),
                          "countries": len(set(country[idx])), "classes": len(set(y[idx])),
                          "errors": int((~ok[idx]).sum())} for g, idx in sel.items()}

    per_class = {}
    for c in sorted(set(y[l1]) | set(y[l4])):
        row = {}
        for tag, idx in (("L1", l1), ("L4-test", l4)):
            hit = ok[idx][y[idx] == c]
            row[tag] = {"images": len(hit), "accuracy": float(hit.mean()) if len(hit) else None}
        per_class[names[c]] = row

    def pairs(idx):
        return Counter(f"{names[y[i]]} -> {names[pred[i]]}" for i in idx)

    errors_l1 = l1[~ok[l1]]
    confident = {tag: idx[(~ok[idx]) & (msp[idx] > 0.9)] for tag, idx in (("L1", l1), ("L4-test", l4))}
    rate = {tag: len(confident[tag]) / len(idx) for tag, idx in (("L1", l1), ("L4-test", l4))}

    evaluation = np.concatenate([sel[g] for g in ("L1", "L2", "L3", "L4")])
    coverage, risk = at_threshold(msp[evaluation], ok[evaluation], threshold)
    source_risk = at_threshold(msp[l4], ok[l4], threshold)[1]
    target_risk = at_threshold(msp[l1], ok[l1], threshold)[1]

    multi = d["flags"]["multi_topic"]
    everything = np.concatenate(list(sel.values()))
    removed_l4 = l4[multi[l4]]

    excluded = np.isin(d["run"].image_ids, sorted(human))
    dropped, kept = l1[excluded[l1]], l1[~excluded[l1]]

    def answered(idx):
        keep = msp[idx] >= threshold
        return {"images": len(idx), "answered": int(keep.sum()), "wrong": int((keep & ~ok[idx]).sum())}

    def kept_and_dropped(idx):
        """What the main threshold keeps among correct predictions and lets through among errors."""
        keep, right = msp[idx] >= threshold, ok[idx]
        return {"correct": share((keep & right).sum(), right.sum()) | {"median_msp": float(np.median(msp[idx][right]))},
                "errors": share((keep & ~right).sum(), (~right).sum()) | {"median_msp": float(np.median(msp[idx][~right]))}}

    accepted_l1 = l1[(msp[l1] >= threshold) & ~ok[l1]]
    kitchen = np.isin(np.array(names)[pred[accepted_l1]], ["cooking_pot", "stove"])

    def confident_errors(idx):
        return int(((~ok[idx]) & (msp[idx] >= 0.9)).sum())

    return {
        "temperature": m["temperature"],
        "threshold_coverage_0.8": threshold,
        "table_i_cohort": cohort,
        "class_level_accuracy": per_class,
        "class_level_l1_confusions_top5": pairs(errors_l1).most_common(5),
        "class_level_wrong_msp_above_0.9": {
            "L1": share(len(confident["L1"]), len(l1)),
            "L4-test": share(len(confident["L4-test"]), len(l4)),
            "rate_ratio_l1_over_l4_test": rate["L1"] / rate["L4-test"],
            "L1_top_pairs": pairs(confident["L1"]).most_common(4),
            "L4-test_top_pairs": pairs(confident["L4-test"]).most_common(4),
        },
        "rq2_risk_ratio_l1_over_l4_test": target_risk / source_risk,
        "rq2_main_threshold_counts": {"L4-test": answered(l4), "L1": answered(l1)},
        "s1_main_threshold_kept_and_dropped": {"L4-test": kept_and_dropped(l4), "L1": kept_and_dropped(l1)},
        "s1_accepted_l1_errors_predicted_cooking_pot_or_stove": share(kitchen.sum(), len(accepted_l1)),
        "s1_accepted_l1_error_pairs": pairs(accepted_l1).most_common(5),
        "discussion_pooled_evaluation": {"images": len(evaluation), "coverage": coverage, "risk": risk},
        "rq3_metadata_filter": {
            "removed_all_groups": share(multi[everything].sum(), len(everything)),
            "removed_L1": int(multi[l1].sum()),
            "removed_L4-test": int(multi[l4].sum()),
            "errors_among_removed_L4-test": int((~ok[removed_l4]).sum()),
            "L4-test_error_rate": float((~ok[l4]).mean()),
        },
        "label_audit": {
            "excluded_L1": share(excluded[l1].sum(), len(l1)),
            "excluded_L4-test": share(excluded[l4].sum(), len(l4)),
            "kept_after_metadata_and_audit": {"L1": int((~excluded[l1] & ~multi[l1]).sum()),
                                              "L4-test": int((~excluded[l4] & ~multi[l4]).sum())},
            "L1_errors_among_excluded": share((~ok[dropped]).sum(), (~ok[l1]).sum()),
            "L1_errors_msp_at_least_0.9": {"excluded": confident_errors(dropped),
                                           "remaining": confident_errors(kept)},
        },
    }


def spot_check():
    """Human spot check of images that both screeners passed (paper: 2 of 12 L1, 0 of 27 L4-test)."""
    def flags(path):
        with path.open(newline="", encoding="utf-8") as f:
            return {r["id"]: r["flag"] for r in csv.DictReader(f)}

    human = flags(SPOTCHECK / "review_long.csv")
    groups = {r["id"]: r["group"] for r in read_csv(SPOTCHECK / "scope.csv")}
    a = flags(SCREENERS / "review_qwen2.5-vl-7b.csv")
    b = flags(SCREENERS / "review_internvl3-8b.csv")
    out = {}
    for image_id, flag in human.items():
        if a[image_id] == "ok" and b[image_id] == "ok":
            row = out.setdefault(groups[image_id], {"passed_by_both": 0, "flagged_by_human": 0})
            row["passed_by_both"] += 1
            row["flagged_by_human"] += flag != "ok"
    return dict(sorted(out.items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    protocol = load_protocol(a.protocol)
    human = {r["id"] for r in read_csv(AUDIT / "label_audit_human.csv") if r["exclude"] == "1"}
    facts = {"variant": "all", "score": "msp",
             "models": {name: model_facts(a.runs / name, protocol, human) for name in (CLIP, SIGLIP)},
             "label_audit_spot_check": spot_check()}
    a.output.write_text(json.dumps(facts, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
