"""E1 intervals that include calibration uncertainty.

The pipeline's household bootstrap resamples only the compared groups and keeps the temperature
(fitted on L4-dev) and the thresholds (fitted on L4-calib) fixed. Here every draw resamples
households in L4-dev, L4-calib, L4-test and each target group, refits the temperature on the
resampled L4-dev with the protocol grid, refits every protocol threshold on the resampled
L4-calib, and only then computes the L1 - L4-test (and L2, L3 - L4-test) differences. MSP, variant
`all`, pooled classes. Draws are shared by both checkpoints (paired), 2,000 per group, seed 0.

    uv run --locked python experiments/e1_core/workflows/e1_calibration_bootstrap.py \
        --run <runs>/siglip2_b16__dollarstreet__en3 --run <runs>/clip_l14__dollarstreet__en3 \
        --fixed <analysis>/gaps.csv --output reports/<folder>
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from vlm_probe.analysis import load_protocol, prepare, selections
from vlm_probe.bootstrap import cluster_draws, interval
from vlm_probe.reliability import at_threshold, auroc, threshold
from vlm_probe.run import load_run
from vlm_probe.scores import fit_temperature, softmax

LABELS = {"clip_l14__dollarstreet__en3": "CLIP ViT-L/14",
          "siglip2_b16__dollarstreet__en3": "SigLIP 2 B/16"}


def evaluate(logits, labels, correct, idx, T, a):
    """Point metrics for every group in idx with temperature T and thresholds fitted on calib."""
    msp = softmax(logits / T).max(axis=1)
    thr = {f"{t['kind']}_{t['value']}": threshold(msp[idx["calib"]], correct[idx["calib"]],
                                                    t["kind"], t["value"]) for t in a["thresholds"]}
    out = {}
    for g, rows in idx.items():
        if g in ("dev", "calib"):
            continue
        m = dict(accuracy=float(correct[rows].mean()), auroc_f=auroc(msp[rows], correct[rows]))
        for name, t in thr.items():
            cov, risk = (None, None) if t is None else at_threshold(msp[rows], correct[rows], t)
            m[f"{name}_coverage"], m[f"{name}_risk"] = cov, risk
        out[g] = m
    return out, thr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", action="append", type=Path, required=True)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--fixed", type=Path, required=True, help="pipeline gaps.csv (fixed calibration)")
    ap.add_argument("--output", type=Path, required=True)
    a_ = ap.parse_args()
    protocol = load_protocol(a_.protocol)
    a = protocol["analysis"]
    data = [prepare(load_run(r), protocol) for r in a_.run]
    first = data[0]
    sel = selections(first, a, "all")
    src, targets = a["source"], a["targets"]
    groups = ["dev", "calib", src, *targets]
    rng = np.random.default_rng(a["bootstrap"]["seed"])
    draws = {g: cluster_draws(first["household"][sel[g]], a["bootstrap"]["resamples"], rng)
             for g in groups}
    with open(a_.fixed, newline="") as f:
        fixed = {(r["run"], r["target"], r["metric"]): r for r in csv.DictReader(f)
                 if r["variant"] == "all" and r["analysis"] == "pooled" and r["score"] == "msp"}

    rows, fits = [], {}
    for d in data:
        name = d["run"].path.name
        logits, labels, correct = d["logits"], d["labels"], d["correct"]
        T0 = fit_temperature(logits[sel["dev"]], labels[sel["dev"]], a["temperature_grid"])
        point, thr0 = evaluate(logits, labels, correct, sel, T0, a)
        boot, temps, thrs = [], [], []
        for b in range(a["bootstrap"]["resamples"]):
            idx = {g: sel[g][draws[g][b]] for g in groups}
            T = fit_temperature(logits[idx["dev"]], labels[idx["dev"]], a["temperature_grid"])
            m, thr = evaluate(logits, labels, correct, idx, T, a)
            boot.append(m)
            temps.append(T)
            thrs.append(thr)
        fits[name] = dict(temperature=T0, thresholds=thr0,
                          temperature_draws={str(t): int(sum(x == t for x in temps))
                                             for t in sorted(set(temps))},
                          threshold_quantiles={k: [float(np.quantile([x[k] for x in thrs
                                                                       if x[k] is not None], q))
                                                   for q in (0.025, 0.5, 0.975)] for k in thr0})
        for tgt in targets:
            for metric in point[tgt]:
                p_t, p_s = point[tgt][metric], point[src][metric]
                delta = None if p_t is None or p_s is None else p_t - p_s
                ci = interval([None if m[tgt][metric] is None or m[src][metric] is None
                               else m[tgt][metric] - m[src][metric] for m in boot])
                fx = fixed.get((name, tgt, metric))
                fl = float(fx["ci_low"]) if fx and fx["ci_low"] else None
                fh = float(fx["ci_high"]) if fx and fx["ci_high"] else None
                rows.append(dict(run=name, model=LABELS.get(name, name), target=tgt, metric=metric,
                                 target_value=p_t, source_value=p_s, delta=delta,
                                 fixed_ci_low=fl, fixed_ci_high=fh,
                                 full_ci_low=ci["ci_low"], full_ci_high=ci["ci_high"],
                                 width_ratio=None if None in (fl, fh, ci["ci_low"], ci["ci_high"])
                                 or fh == fl else (ci["ci_high"] - ci["ci_low"]) / (fh - fl),
                                 valid_resamples=ci["valid_resamples"]))
    a_.output.mkdir(parents=True, exist_ok=True)
    with open(a_.output / "calibration_bootstrap.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (a_.output / "calibration_fits.json").write_text(json.dumps(fits, indent=2) + "\n")
    for r in rows:
        if r["target"] == "L1" or r["metric"] == "auroc_f":
            fmt = lambda v: "  -   " if v is None else f"{v:+.3f}"  # noqa: E731
            print(r["model"][:6], r["target"], r["metric"].ljust(22), fmt(r["delta"]),
                  f"fixed [{fmt(r['fixed_ci_low'])}, {fmt(r['fixed_ci_high'])}]",
                  f"full [{fmt(r['full_ci_low'])}, {fmt(r['full_ci_high'])}]",
                  "" if r["width_ratio"] is None else f"x{r['width_ratio']:.2f}")


if __name__ == "__main__":
    main()
