"""E1: split the AURC gap into an accuracy part and a ranking part (E-AURC).

AURC is the area under the selective-risk-coverage curve. For a group with a given set of right and
wrong predictions, the smallest possible AURC, AURC*, comes from a perfect ranking that puts every
right prediction above every wrong one; it depends only on the error rate. The excess,
E-AURC = AURC - AURC* (Geifman et al., ICLR 2019), is the part caused by imperfect ranking. Hence

    AURC(L1) - AURC(L4-test) = [AURC*(L1) - AURC*(L4-test)] + [E-AURC(L1) - E-AURC(L4-test)]
                                 accuracy part                   ranking part

AURC uses the pipeline's definition (`vlm_probe.reliability.aurc`); AURC* plugs a perfect,
tie-free ranking into the same function. MSP with the pipeline's fitted temperature, variant
`all`, pooled classes. Household bootstrap, 2,000 draws per group, seed 0, shared by both runs.

    uv run --locked python experiments/e1_core/workflows/e1_eaurc.py \
        --run <runs>/siglip2_b16__dollarstreet__en3 --run <runs>/clip_l14__dollarstreet__en3 \
        --output reports/<folder>
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from vlm_probe.analysis import fit, load_protocol, prepare, selections
from vlm_probe.bootstrap import cluster_draws, interval
from vlm_probe.reliability import aurc
from vlm_probe.run import load_run

LABELS = {"clip_l14__dollarstreet__en3": "CLIP ViT-L/14",
          "siglip2_b16__dollarstreet__en3": "SigLIP 2 B/16"}


def parts(score, correct):
    """(AURC, AURC*, E-AURC) for one group."""
    oracle = correct.astype(float) + np.arange(len(correct)) * 1e-9  # perfect, tie-free ranking
    a, a_star = aurc(score, correct), aurc(oracle, correct)
    return a, a_star, a - a_star


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", action="append", type=Path, required=True)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--output", type=Path, required=True)
    a_ = ap.parse_args()
    protocol = load_protocol(a_.protocol)
    a = protocol["analysis"]
    data = [prepare(load_run(r), protocol) for r in a_.run]
    first = data[0]
    sel = selections(first, a, "all")
    src, targets = a["source"], a["targets"]
    rng = np.random.default_rng(a["bootstrap"]["seed"])
    draws = {g: cluster_draws(first["household"][sel[g]], a["bootstrap"]["resamples"], rng)
             for g in [src, *targets]}
    names = ("aurc", "aurc_optimal", "e_aurc")
    rows = []
    for d in data:
        run = d["run"].path.name
        msp, ok = fit(d, selections(d, a, "all"), a)["scores"]["msp"], d["correct"]
        point = {g: parts(msp[sel[g]], ok[sel[g]]) for g in [src, *targets]}
        boot = {g: [parts(msp[sel[g][i]], ok[sel[g][i]]) for i in draws[g]] for g in [src, *targets]}
        for tgt in targets:
            for k, metric in enumerate(names):
                diffs = [t[k] - s[k] for t, s in zip(boot[tgt], boot[src])]
                rows.append(dict(run=run, model=LABELS.get(run, run), target=tgt, metric=metric,
                                 target_value=point[tgt][k], source_value=point[src][k],
                                 delta=point[tgt][k] - point[src][k], **interval(diffs)))
            share = [(t[2] - s[2]) / (t[0] - s[0]) if t[0] != s[0] else None
                     for t, s in zip(boot[tgt], boot[src])]
            d_aurc = point[tgt][0] - point[src][0]
            rows.append(dict(run=run, model=LABELS.get(run, run), target=tgt,
                             metric="ranking_share_of_aurc_gap", target_value=None, source_value=None,
                             delta=(point[tgt][2] - point[src][2]) / d_aurc, **interval(share)))
    a_.output.mkdir(parents=True, exist_ok=True)
    with open(a_.output / "eaurc.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        fmt = lambda v: "  -   " if v is None else f"{v:.3f}"  # noqa: E731
        print(r["model"][:6], r["target"], r["metric"].ljust(26), fmt(r["source_value"]),
              fmt(r["target_value"]), f"{r['delta']:+.3f}",
              f"[{fmt(r['ci_low'])}, {fmt(r['ci_high'])}]")


if __name__ == "__main__":
    main()
