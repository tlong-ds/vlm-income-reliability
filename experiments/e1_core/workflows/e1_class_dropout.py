"""Post hoc E1 sensitivity: AUROC_f gap (L1 minus L4-test) with one class left out at a time.

Motivated by the automated label audit, which flagged every L1 `light_fixture` image: the three
Dollar Street "light source" topics are mapped to the class name "light fixture", which does not
describe the torches, kerosene lamps and cooking fires photographed in L1 homes. This analysis was
not planned before the results were seen and is reported as exploratory.

Variant `all`, pooled classes, MSP with the pipeline's fitted temperature; household bootstrap with
2,000 draws per group (seed 0), drawn once and reused for every left-out class and both runs.

    uv run --locked python experiments/e1_core/workflows/e1_class_dropout.py \
        --run <runs>/siglip2_b16__dollarstreet__en3 --run <runs>/clip_l14__dollarstreet__en3 \
        --output reports/<folder>/class_dropout.csv
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from vlm_probe.analysis import fit, load_protocol, prepare, selections
from vlm_probe.bootstrap import cluster_draws, interval
from vlm_probe.reliability import auroc
from vlm_probe.run import load_run

LABELS = {"clip_l14__dollarstreet__en3": "CLIP ViT-L/14",
          "siglip2_b16__dollarstreet__en3": "SigLIP 2 B/16"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", action="append", type=Path, required=True)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    protocol = load_protocol(a.protocol)
    spec = protocol["analysis"]
    data = [prepare(load_run(r), protocol) for r in a.run]
    first = data[0]
    sel = selections(first, spec, "all")
    l1, l4 = sel["L1"], sel["L4"]
    rng = np.random.default_rng(0)
    d1 = cluster_draws(first["household"][l1], 2000, rng)
    d4 = cluster_draws(first["household"][l4], 2000, rng)
    classes = first["run"].class_ids
    rows = []
    for d in data:
        name = d["run"].path.name
        msp = fit(d, selections(d, spec, "all"), spec)["scores"]["msp"]
        y, lab = d["correct"], d["labels"]
        for c in [None, *range(len(classes))]:
            k1 = l1 if c is None else l1[lab[l1] != c]
            k4 = l4 if c is None else l4[lab[l4] != c]
            if c is not None and len(k1) == len(l1) and len(k4) == len(l4):
                continue  # class absent from both groups
            gap = auroc(msp[k1], y[k1]) - auroc(msp[k4], y[k4])
            boot = []
            for i1, i4 in zip(d1, d4):
                s1, s4 = l1[i1], l4[i4]
                if c is not None:
                    s1, s4 = s1[lab[s1] != c], s4[lab[s4] != c]
                a1, a4 = auroc(msp[s1], y[s1]), auroc(msp[s4], y[s4])
                boot.append(None if a1 is None or a4 is None else a1 - a4)
            rows.append(dict(run=name, model=LABELS.get(name, name),
                             left_out="none" if c is None else classes[c],
                             l1_images=len(k1), l4test_images=len(k4),
                             l1_auroc_f=auroc(msp[k1], y[k1]), l4test_auroc_f=auroc(msp[k4], y[k4]),
                             gap=gap, **interval(boot)))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with open(a.output, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["model"][:6], r["left_out"].ljust(24), r["l1_images"], r["l4test_images"],
              f"{r['gap']:+.3f} [{r['ci_low']:+.3f}, {r['ci_high']:+.3f}]")


if __name__ == "__main__":
    main()
