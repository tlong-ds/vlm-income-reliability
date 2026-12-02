"""Compare a fresh E1 run with the released run of the same checkpoint.

A rerun on other hardware (CUDA, MPS, CPU) cannot give the same bits, so the check is in two parts:
  1. inputs must be identical: model id and revision, classes, prompts, and every image row of
     run.json (id, order, sha256 of the file, label, household, income, topics);
  2. outputs must agree within tolerance: cosine between new and released image embeddings
     (minimum over images >= --min-cosine), the same for text embeddings, and top-1 prediction
     agreement per prompt condition (>= --min-agreement).
Prints one line per check and exits 1 if any fails.

    uv run --locked python experiments/e1_core/workflows/e1_compare_runs.py \
        --run outputs/pipeline/e1/runs/clip_l14__dollarstreet__en3 \
        --ref outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs/clip_l14__dollarstreet__en3
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["id"], r["condition"]): r for r in csv.DictReader(f)}


def cosine(a, b):
    a = a.reshape(-1, a.shape[-1]).astype(np.float64)
    b = b.reshape(-1, b.shape[-1]).astype(np.float64)
    return (a * b).sum(1) / np.linalg.norm(a, axis=1) / np.linalg.norm(b, axis=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--ref", type=Path, required=True)
    ap.add_argument("--min-cosine", type=float, default=0.999)
    ap.add_argument("--min-agreement", type=float, default=0.99)
    a = ap.parse_args()

    new, ref = (json.loads((p / "run.json").read_text(encoding="utf-8")) for p in (a.run, a.ref))
    checks = [(f"same {k}", new[k] == ref[k]) for k in ("classes", "prompts", "images")]
    checks.insert(0, ("same model and revision",
                      (new["model"]["id"], new["model"]["revision"])
                      == (ref["model"]["id"], ref["model"]["revision"])))
    zn, zr = np.load(a.run / "embeddings.npz"), np.load(a.ref / "embeddings.npz")
    lines = []
    for key in ("image", "text"):
        c = cosine(zn[key], zr[key])
        lines.append(f"{key} embeddings: cosine min {c.min():.6f}, mean {c.mean():.6f}")
        checks.append((f"{key} embedding cosine >= {a.min_cosine}", bool(c.min() >= a.min_cosine)))
    pn, pr = rows(a.run / "predictions.csv"), rows(a.ref / "predictions.csv")
    checks.append(("same prediction rows", pn.keys() == pr.keys()))
    for cond in sorted({c for _, c in pr}):
        keys = [k for k in pr if k[1] == cond]
        agree = np.mean([pn[k]["prediction"] == pr[k]["prediction"] for k in keys if k in pn])
        acc = [np.mean([int(p[k]["correct"]) for k in keys if k in p]) for p in (pn, pr)]
        lines.append(f"{cond}: top-1 agreement {agree:.4f}, accuracy {acc[0]:.4f} vs {acc[1]:.4f}")
        checks.append((f"{cond} top-1 agreement >= {a.min_agreement}", bool(agree >= a.min_agreement)))
    print(f"{a.run.name}: device {new['device']} vs {ref['device']}")
    for line in lines:
        print("  " + line)
    for name, ok in checks:
        print(f"{'OK  ' if ok else 'FAIL'} {name}")
    if not all(ok for _, ok in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
