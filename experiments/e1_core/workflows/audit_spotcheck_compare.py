"""Compare a human spot-check with each automated reviewer, by income group.

Agreement is reported on the binary decision that matters for exclusion (`ok` vs any other
flag) and on the five flags. Rows are limited to the spot-check IDs.

    uv run --locked python experiments/e1_core/workflows/audit_spotcheck_compare.py \
        --human outputs/e1-audit/spotcheck/review_<name>.csv --scope outputs/e1-audit/spotcheck/scope.csv \
        --auto outputs/e1-audit/auto/review_qwen2.5-vl-7b.csv outputs/e1-audit/auto/review_internvl3-8b.csv
"""
import argparse
import csv
from collections import Counter
from pathlib import Path


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--human", type=Path, required=True)
    ap.add_argument("--scope", type=Path, required=True)
    ap.add_argument("--auto", type=Path, nargs="+", required=True)
    a = ap.parse_args()
    human = {k: r for k, r in read(a.human).items() if r["flag"].strip()}
    scope = read(a.scope)
    ids = sorted(set(human) & set(scope))
    print(f"human flags: {len(ids)} rows;",
          {g: dict(Counter(human[i]['flag'] for i in ids if scope[i]['group'] == g))
           for g in ("L1", "L4-test")})
    print("reviewer,group,n,human_nonok,auto_nonok,agree_binary,kappa_binary,agree_5flag,"
          "auto_flags_human_ok,auto_ok_human_flags")
    for path in a.auto:
        auto = read(path)
        name = path.stem.removeprefix("review_")
        for g in ("L1", "L4-test", "all"):
            sel = [i for i in ids if g == "all" or scope[i]["group"] == g]
            h = [human[i]["flag"] != "ok" for i in sel]
            if "exclude" in next(iter(auto.values())):  # adjudicated audit: exclusion decision
                m = [auto[i]["exclude"] == "1" for i in sel]
                five = float("nan")
            else:
                m = [auto[i]["flag"] != "ok" for i in sel]
                five = sum(human[i]["flag"] == auto[i]["flag"] for i in sel) / len(sel)
            print(name, g, len(sel), sum(h), sum(m),
                  f"{sum(x == y for x, y in zip(h, m)) / len(sel):.2f}", f"{kappa(h, m):.2f}",
                  f"{five:.2f}", sum(x and not y for x, y in zip(m, h)),
                  sum(y and not x for x, y in zip(m, h)), sep=",")


if __name__ == "__main__":
    main()
