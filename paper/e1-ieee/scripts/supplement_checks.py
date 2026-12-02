"""Reproduce the class-support, fixed-threshold audit, leave-one-household, and prompt checks in the
E1 paper and supplement.

- audit_with_original_cutoff: Supplement S1, risk and coverage after the label audit with the
  original temperature and 80%-coverage threshold.
- audited_class_support: Supplement S2 intervals, plus the number of bootstrap draws in which L1 and
  L4-test keep different class sets (paper, "Label audit and class support": 36-37% of draws).
- leave_one_household: paper, "Uncertainty": range of the pooled AUROC_f gap when one L1 or L4-test
  household is left out (variant all, MSP, fitted temperature kept).
- prompt_punctuation: Supplement S2, SigLIP 2 prompts without the trailing period.
"""

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from vlm_probe.analysis import VARIANTS, fit, gap, load_protocol, prepare, read_csv, selections
from vlm_probe.bootstrap import cluster_draws, interval
from vlm_probe.reliability import at_threshold, auroc
from vlm_probe.run import load_run


def evaluation_draws(data, settings, cohorts):
    """Consume the same groups in the same order as the main household bootstrap."""
    design = settings["bootstrap"]
    rng = np.random.default_rng(design["seed"])
    groups = [settings["source"], *settings["targets"]]
    draws = {}
    for variant, cohort in cohorts.items():
        draws[variant] = {}
        for group in groups:
            rows = cohort[group]
            indices = cluster_draws(data["household"][rows], design["resamples"], rng)
            draws[variant][group] = [rows[draw] for draw in indices]
    return draws


def class_support(data, score, source, target, pairs, minimum):
    labels, correct = data["labels"], data["correct"]
    eligible, weights = [], []
    for class_id in np.intersect1d(labels[source], labels[target]):
        groups = [correct[rows[labels[rows] == class_id]] for rows in (source, target)]
        if all(min(ok.sum(), (~ok).sum()) >= minimum for ok in groups):
            eligible.append(class_id)
            weights.append(sum(len(ok) for ok in groups))
    if not eligible:
        raise ValueError("No class has enough correct and incorrect predictions in both groups")
    weights = np.asarray(weights)

    def class_aucs(rows):
        subsets = (rows[labels[rows] == class_id] for class_id in eligible)
        return np.array([auroc(score[idx], correct[idx]) for idx in subsets], dtype=float)

    common, complete, different_sets = [], [], 0
    for target_rows, source_rows in pairs:
        target_aucs, source_aucs = class_aucs(target_rows), class_aucs(source_rows)
        # The paper's procedure renormalizes weights within each group, so the two groups use
        # different classes whenever a class AUROC is defined in one group but not the other.
        different_sets += bool((np.isfinite(target_aucs) != np.isfinite(source_aucs)).any())
        differences = target_aucs - source_aucs
        keep = np.isfinite(differences)
        if keep.any():
            mean = np.average(differences[keep], weights=weights[keep])
            common.append(mean)
            if keep.all():
                complete.append(mean)
    return {
        "eligible_classes": [data["run"].class_ids[c] for c in eligible],
        "delta": float(np.average(class_aucs(target) - class_aucs(source), weights=weights)),
        "shared_classes_per_draw": interval(common),
        "all_classes_retained": interval(complete),
        "draws_with_different_class_sets": {"count": different_sets, "resamples": len(pairs)},
    }


def leave_one_household(data, score, source, target):
    """Pooled AUROC_f gap (target minus source) with one source or target household left out."""
    correct, household = data["correct"], data["household"]

    def ranking(rows):
        return auroc(score[rows], correct[rows])

    full_target, full_source = ranking(target), ranking(source)
    deltas = {}
    for name in sorted(set(household[target])):
        deltas[("target", name)] = ranking(target[household[target] != name]) - full_source
    for name in sorted(set(household[source])):
        deltas[("source", name)] = full_target - ranking(source[household[source] != name])
    (low_group, low_home), low = min(deltas.items(), key=lambda item: item[1])
    (high_group, high_home), high = max(deltas.items(), key=lambda item: item[1])
    return {
        "delta": full_target - full_source,
        "households_left_out": len(deltas),
        "delta_min": low,
        "delta_min_left_out": {"group": low_group, "household": low_home},
        "delta_max": high,
        "delta_max_left_out": {"group": high_group, "household": high_home},
        "all_negative": bool(high < 0),
    }


def cutoff_metrics(data, model, source, target, pairs):
    score, correct = model["scores"]["msp"], data["correct"]
    threshold = model["thresholds"]["msp"]["coverage_0.8"]

    def measure(rows):
        return at_threshold(score[rows], correct[rows], threshold)

    draws = [(measure(t), measure(s)) for t, s in pairs]
    src, tgt = measure(source), measure(target)
    return {
        "temperature": model["temperature"],
        "threshold": threshold,
        **{
            metric: gap(tgt[i], src[i], [(t[i], s[i]) for t, s in draws])
            for i, metric in enumerate(("coverage", "risk"))
        },
    }


def prompt_punctuation(run, protocol, source, target, pairs):
    from vlm_probe.model import Encoder

    checkpoint = run.info["model"]
    encoder = Encoder(checkpoint["id"], checkpoint["revision"], "cpu")
    original = [prompt for row in run.prompts for prompt in row["prompts"]]
    revised = [prompt.removesuffix(".") for prompt in original]
    original_embeddings = encoder.encode_texts(original).reshape(run.text_emb.shape)
    max_difference = float(np.abs(original_embeddings - run.text_emb).max())
    if max_difference > 1e-3:
        raise ValueError(f"Original prompt embeddings differ from the saved run by {max_difference}")
    revised_embeddings = encoder.encode_texts(revised).reshape(run.text_emb.shape)
    data = prepare(replace(run, text_emb=revised_embeddings), protocol)
    settings = protocol["analysis"]
    model = fit(data, selections(data, settings, "all"), settings)
    score, correct = model["scores"]["msp"], data["correct"]

    def ranking(rows):
        return auroc(score[rows], correct[rows])

    return {
        "prompts_changed": sum(old != new for old, new in zip(original, revised)),
        "old_embedding_max_abs_difference": max_difference,
        "auroc_f": gap(ranking(target), ranking(source), [(ranking(t), ranking(s)) for t, s in pairs]),
        "operating_point": cutoff_metrics(data, model, source, target, pairs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True, help="Directory containing both E1 runs")
    parser.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    parser.add_argument("--audit", type=Path, required=True, help="Human-adjudicated label audit CSV")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    protocol = load_protocol(args.protocol)
    protocol["flagged"] = {row["id"] for row in read_csv(args.audit) if row["exclude"] == "1"}
    settings = protocol["analysis"]
    source, target = settings["source"], "L1"
    results = {"comparison": "L1 minus L4-test", "bootstrap": settings["bootstrap"], "models": {}}

    for name in ("clip_l14__dollarstreet__en3", "siglip2_b16__dollarstreet__en3"):
        run = load_run(args.runs / name)
        data = prepare(run, protocol)
        cohorts = {variant: selections(data, settings, variant) for variant in VARIANTS}
        draws = evaluation_draws(data, settings, cohorts)
        original, audited = (fit(data, cohorts[variant], settings) for variant in VARIANTS)
        rows = cohorts["audited"]
        pairs = list(zip(draws["audited"][target], draws["audited"][source]))
        model = results["models"][name] = {
            "audit_with_original_cutoff": cutoff_metrics(data, original, rows[source], rows[target], pairs),
            "audited_class_support": class_support(
                data, audited["scores"]["msp"], rows[source], rows[target], pairs,
                settings["class_control"]["min_per_outcome"],
            ),
            "leave_one_household": leave_one_household(
                data, original["scores"]["msp"], cohorts["all"][source], cohorts["all"][target],
            ),
        }
        if run.info["model"]["id"] == "google/siglip2-base-patch16-224":
            rows = cohorts["all"]
            pairs = list(zip(draws["all"][target], draws["all"][source]))
            model["prompt_punctuation"] = prompt_punctuation(
                run, protocol, rows[source], rows[target], pairs,
            )
    args.output.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
