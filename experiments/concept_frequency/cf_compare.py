"""Compare fresh concept-frequency predictions with the saved ones of the same model and dataset.

Inputs must be identical (the same image IDs with the same true class); outputs must agree within
tolerance, since GPU kernels differ between machines: top-1 agreement >= --min-agreement and the
largest change of the softmax confidence (msp) <= --max-msp. Exits 1 if a check fails.

    uv run --locked python experiments/concept_frequency/cf_compare.py \
        --new outputs/pipeline/cf/pilot-imagenet/predictions.csv \
        --ref outputs/concept-frequency/pilot-v1/predictions.csv
"""
import argparse
import csv
from pathlib import Path


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["image_id"]: r for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--new", type=Path, required=True)
    ap.add_argument("--ref", type=Path, required=True)
    ap.add_argument("--min-agreement", type=float, default=0.99)
    ap.add_argument("--max-msp", type=float, default=0.02)
    a = ap.parse_args()
    new, ref = read(a.new), read(a.ref)
    shared = [k for k in ref if k in new]
    agree = sum(new[k]["predicted_class"] == ref[k]["predicted_class"] for k in shared) / len(shared)
    dmsp = max(abs(float(new[k]["msp"]) - float(ref[k]["msp"])) for k in shared)
    acc = [sum(int(p[k]["correct"]) for k in shared) / len(shared) for p in (new, ref)]
    checks = [("same image ids", new.keys() == ref.keys()),
              ("same true classes", all(new[k]["true_class"] == ref[k]["true_class"] for k in shared)),
              (f"top-1 agreement >= {a.min_agreement}", agree >= a.min_agreement),
              (f"max |msp change| <= {a.max_msp}", dmsp <= a.max_msp)]
    print(f"{a.new}: {len(shared)} images, agreement {agree:.4f}, max |msp change| {dmsp:.5f}, "
          f"accuracy {acc[0]:.4f} vs {acc[1]:.4f}")
    for name, ok in checks:
        print(f"{'OK  ' if ok else 'FAIL'} {name}")
    if not all(ok for _, ok in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
