"""Check the saved E1 runs and compare a reproduce.sh output folder with the committed results.

    uv run --locked python paper/e1-ieee/scripts/compare_outputs.py check-runs <runs_dir>
    uv run --locked python paper/e1-ieee/scripts/compare_outputs.py compare <reproduce_out>

check-runs  SHA-256 of the files of both runs against outputs/e1-cpu-verification/verification.json.
compare     every regenerated table, JSON file, generated Markdown file and figure against the copy in
            the repository. CSV and JSON cells must have equal text, numbers may differ by at most
            --tol; Markdown must be identical; PNG figures must match pixel for pixel. Outputs of
            skipped steps are reported as MISSING. Exit status 1 if anything differs.
Run from the repository root.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

from vlm_probe.e1 import CLIP, EXPORT, SIGLIP

RUNS = (SIGLIP, CLIP)
ANALYSIS = ("gaps.csv", "summary.csv", "groups.csv", "exclusions.csv")


def checks():
    """(step, produced path relative to the output folder, committed path)."""
    items = []

    def add(step, produced, committed, names):
        items.extend((step, Path(produced) / n, Path(committed) / n) for n in names)

    add("1 E1 analysis", "analysis", "outputs/e1-cpu-verification/cpu", ANALYSIS)
    add("2 human audit", "human/analysis", "outputs/e1-audit/human/analysis", ANALYSIS)
    add("3 RQ2 transfer", "rq2", "reports/2026-12-01__exploratory__e1-rq4/analysis",
        ("01_threshold_transfer.csv", "02_risk_coverage_grid.csv",
         "03_accuracy_auroc_crosscheck.csv", "01_threshold_transfer.md", "report.md"))
    add("4 RQ3 sensitivity", "rq3", "reports/2026-11-30__exploratory__e1-rq3/analysis",
        ("01_cohort_reconciliation.csv", "02_dedup_by_group.csv", "03_composition_by_group.csv",
         "04_sensitivity_auroc_f_L1.csv", "04_sensitivity_auroc_f_all_targets.csv",
         "05_filter_effect.csv", "06_class_support_audited.csv", "06_class_support_long.csv",
         "07_recompute_check.csv"))
    add("5 E-AURC", "eaurc", "reports/2026-12-02__exploratory__e1-eaurc", ("eaurc.csv",))
    add("6 refit bootstrap", "calibration", "reports/2026-12-02__exploratory__e1-calibration-bootstrap",
        ("calibration_bootstrap.csv", "calibration_fits.json"))
    add("7 continuous income", "income", "reports/2026-12-01__exploratory__e1-income-continuous",
        ("bins.csv", "coefficients.csv", "design.json"))
    add("8 class dropout", ".", "reports/2026-12-01__exploratory__e1-label-audit", ("class_dropout.csv",))
    add("9 supplement checks", ".", "paper/e1-ieee", ("supplement_checks.json",))
    add("13 paper text numbers", ".", "paper/e1-ieee", ("paper_facts.json",))
    add("14 cohort dedup", "dedup", EXPORT, ("duplicate_content.csv", "cohort_flow.json",
                                                    "cohort_pre_dedup.csv"))
    add("10 light source", "light-source/analysis", "outputs/e1-relabel-light-source/analysis", ANALYSIS)
    for run in RUNS:
        add("10 light source", f"light-source/runs/{run}", f"outputs/e1-relabel-light-source/runs/{run}",
            ("predictions.csv", "metrics.json"))
    add("11 figures", "figures", "paper/e1-ieee/figures",
        ("fig_examples.png", "fig_risk_coverage.png", "fig_classes.png", "fig_income.png"))
    add("12 concept frequency", "cf/pilot", "reports/2026-12-01__exploratory__concept-frequency-pilot/analysis",
        ("01_class_table.csv", "02_support_by_count_group.csv", "03_incremental_value.csv",
         "04_excluded_by_group.csv", "summary.json"))
    add("12 concept frequency", "cf/liw", "reports/2026-12-02__exploratory__concept-frequency-liw/analysis",
        ("01_class_table.csv", "02_support_by_count_group.csv", "03_incremental_value.csv",
         "05_cross_dataset.csv", "summary.json"))
    proxy = [f"classes_{d}_{m}.csv" for d in ("imagenet", "let-it-wag")
             for m in ("clip_l14", "openclip_b32_laion400m", "siglip2_b16", "siglip2_b16_canon")]
    add("12 concept frequency", "cf/proxy", "reports/2026-12-02__exploratory__concept-frequency-proxy/analysis",
        (*proxy, "incremental_value.csv", "summary.json"))
    return items


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def same_value(a, b, tol):
    if a == b:
        return True
    x, y = number(a), number(b)
    if x is None or y is None:
        return a in ("", "nan", None) and b in ("", "nan", None)
    if math.isnan(x) and math.isnan(y):
        return True
    return abs(x - y) <= tol


def compare_csv(new, old, tol):
    read = lambda p: list(csv.reader(p.open(newline="", encoding="utf-8")))  # noqa: E731
    a, b = read(new), read(old)
    if a[:1] != b[:1]:
        return "header differs"
    if len(a) != len(b):
        return f"{len(a) - 1} rows instead of {len(b) - 1}"
    bad = [(i, j) for i, (ra, rb) in enumerate(zip(a, b)) for j in range(max(len(ra), len(rb)))
           if not same_value(ra[j] if j < len(ra) else None, rb[j] if j < len(rb) else None, tol)]
    if bad:
        i, j = bad[0]
        return f"{len(bad)} cells differ, first: row {i}, column {a[0][j]!r}"
    return None


def compare_json(new, old, tol):
    diffs = []

    def walk(x, y, path):
        if isinstance(x, dict) and isinstance(y, dict):
            for key in sorted(set(x) | set(y)):
                walk(x.get(key), y.get(key), f"{path}/{key}")
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
            for k, (u, v) in enumerate(zip(x, y)):
                walk(u, v, f"{path}[{k}]")
        elif isinstance(x, (int, float)) and isinstance(y, (int, float)) \
                and not isinstance(x, bool) and not isinstance(y, bool):
            if not same_value(x, y, tol):
                diffs.append(path)
        elif x != y:
            diffs.append(path)

    walk(json.loads(new.read_text(encoding="utf-8")), json.loads(old.read_text(encoding="utf-8")), "")
    return f"{len(diffs)} values differ, first: {diffs[0]}" if diffs else None


def compare_png(new, old):
    import numpy as np
    from PIL import Image

    a = np.asarray(Image.open(new).convert("RGB"), dtype=int)
    b = np.asarray(Image.open(old).convert("RGB"), dtype=int)
    if a.shape != b.shape:
        return f"size {a.shape[1]}x{a.shape[0]} instead of {b.shape[1]}x{b.shape[0]}"
    pixels = int((np.abs(a - b).sum(axis=2) > 0).sum())
    return f"{pixels} pixels differ" if pixels else None


def compare(out, tol):
    failed = missing = 0
    for step, produced, committed in checks():
        new, old = out / produced, committed
        if not new.exists():
            status, missing = "MISSING (step skipped)", missing + 1
        else:
            kind = new.suffix
            problem = (compare_csv(new, old, tol) if kind == ".csv" else
                       compare_json(new, old, tol) if kind == ".json" else
                       compare_png(new, old) if kind == ".png" else
                       None if new.read_bytes() == old.read_bytes() else "text differs")
            status = "SAME" if problem is None else f"DIFF: {problem}"
            failed += problem is not None
        print(f"{step:22s} {status:24s} {committed}")
    total = len(checks())
    print(f"\n{total - failed - missing} same, {failed} different, {missing} missing (of {total})")
    return 1 if failed else 0


def check_runs(runs):
    record = json.loads(Path("outputs/e1-cpu-verification/verification.json").read_text())
    problems = []
    for run, info in record["runs"].items():
        for name, expected in info["files"].items():
            path = runs / run / name
            if not path.exists():
                problems.append(f"missing {path}")
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != expected:
                problems.append(f"{path}: sha256 {digest[:12]}..., expected {expected[:12]}...")
    for line in problems:
        print(line, file=sys.stderr)
    if not problems:
        print(f"{runs}: both runs match the SHA-256 recorded in verification.json")
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("check-runs").add_argument("runs", type=Path)
    cmp = sub.add_parser("compare")
    cmp.add_argument("out", type=Path)
    cmp.add_argument("--tol", type=float, default=1e-10)
    a = ap.parse_args()
    sys.exit(check_runs(a.runs) if a.command == "check-runs" else compare(a.out, a.tol))


if __name__ == "__main__":
    main()
