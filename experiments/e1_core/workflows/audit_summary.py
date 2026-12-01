"""Summarise a merged label audit by group: flag counts, exclusions, agreement and Cohen's kappa.

    uv run --locked python experiments/e1_core/workflows/audit_summary.py \
        --audit outputs/e1-audit/draft2/proposed_label_audit.csv \
        --scope outputs/e1-audit/draft2/scope.csv
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

FLAGS = ("ok", "mismatch", "ambiguous", "multi_topic", "unreadable")


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kappa(a, b):
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--audit", type=Path, required=True)
    ap.add_argument("--scope", type=Path, required=True)
    a = ap.parse_args()
    group = {r["id"]: r["group"] for r in read(a.scope)}
    rows = read(a.audit)
    print("group,images,agree,agreement,kappa,kappa_ok_vs_not,to_adjudicate,excluded,"
          + ",".join(f"{f}_a,{f}_b" for f in FLAGS))
    for g in sorted({group[r["id"]] for r in rows}) + ["all"]:
        sel = [r for r in rows if g == "all" or group[r["id"]] == g]
        fa, fb = [r["flag_a"] for r in sel], [r["flag_b"] for r in sel]
        agree = sum(x == y for x, y in zip(fa, fb))
        ca, cb = Counter(fa), Counter(fb)
        binary = kappa([x == "ok" for x in fa], [y == "ok" for y in fb])
        print(g, len(sel), agree, f"{agree / len(sel):.3f}", f"{kappa(fa, fb):.3f}", f"{binary:.3f}",
              sum(r["exclude"] == "" for r in sel), sum(r["exclude"] == "1" for r in sel),
              ",".join(f"{ca[f]},{cb[f]}" for f in FLAGS), sep=",")


if __name__ == "__main__":
    main()
