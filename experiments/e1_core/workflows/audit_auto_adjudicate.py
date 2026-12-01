"""Fill `exclude` in a merged audit from two automated reviewers with a fixed rule.

Rule fixed on 2026-12-01 before any automated flag was seen:
  consensus (primary)  exclude=1 only when both reviewers give a flag other than `ok`
  any (sensitivity)    exclude=1 when at least one reviewer gives a flag other than `ok`
Rows where the two flags already agree keep the value written by `e1_audit.py merge`
(identical under both rules). The note records that the decision was automatic.

    uv run --locked python experiments/e1_core/workflows/audit_auto_adjudicate.py \
        --merged outputs/e1-audit/auto/merged.csv --rule consensus \
        --output outputs/e1-audit/auto/label_audit_consensus.csv
"""
import argparse
import csv
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--merged", type=Path, required=True)
    ap.add_argument("--rule", choices=("consensus", "any"), required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    with open(a.merged, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0])
    for r in rows:
        bad = [r["flag_a"] != "ok", r["flag_b"] != "ok"]
        decision = all(bad) if a.rule == "consensus" else any(bad)
        r["exclude"] = str(int(decision))
        tag = f"auto:{a.rule}"
        r["note"] = f"{tag} | {r['note']}" if r["note"] else tag
    if a.output.exists():
        raise FileExistsError(f"Use a new output path: {a.output}")
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows; {sum(r['exclude'] == '1' for r in rows)} excluded under rule {a.rule}.")


if __name__ == "__main__":
    main()
