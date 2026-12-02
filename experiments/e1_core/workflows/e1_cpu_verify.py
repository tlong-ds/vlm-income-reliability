"""Re-run the E1 analysis on this machine and compare it cell by cell with an exported analysis.

Checks, in order:
  1. the runs agree with each other on image order, image SHA-256, label, household, classes
     and prompts (they are analysed as a pair);
  2. the protocol file hashes recorded in the exported fit.json equal the current protocol's, or
     differ only by a class_map revision recorded in protocol.json (`class_map_revisions`: a
     change of the free-text reason column, with the decision columns unchanged);
  3. `vlm-probe analyze` on the same runs, in the same order, reproduces gaps.csv, summary.csv,
     groups.csv and exclusions.csv: text cells must be equal, numeric cells within --tol.
Writes <output>/cpu/ (the new analysis), diffs.csv (every cell outside tolerance) and
verification.json (all checks, environment and the largest difference).

    uv run --locked python experiments/e1_core/workflows/e1_cpu_verify.py \
        --original <export>/analysis/paired-clip-siglip2 \
        --run <runs>/siglip2_b16__dollarstreet__en3 --run <runs>/clip_l14__dollarstreet__en3 \
        --output outputs/e1-cpu-verification
"""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
from pathlib import Path

from vlm_probe.analysis import load_protocol
from vlm_probe.data import sha256
from vlm_probe.datasets.dollarstreet import class_map_matches
from vlm_probe.run import git_state, load_run

TABLES = ("gaps.csv", "summary.csv", "groups.csv", "exclusions.csv")


def number(text):
    try:
        return float(text)
    except ValueError:
        return None


def compare(name, original, new, tol):
    with open(original, newline="", encoding="utf-8") as f:
        a = list(csv.DictReader(f))
    with open(new, newline="", encoding="utf-8") as f:
        b = list(csv.DictReader(f))
    if len(a) != len(b) or (a and list(a[0]) != list(b[0])):
        raise ValueError(f"{name}: shape differs ({len(a)} vs {len(b)} rows)")
    diffs, numeric = [], 0
    for i, (x, y) in enumerate(zip(a, b)):
        key = " | ".join(x[k] for k in ("run", "variant", "analysis", "target", "score", "metric")
                         if k in x)
        for col in x:
            u, v = number(x[col]), number(y[col])
            if u is not None and v is not None:
                numeric += 1
                both_nan = math.isnan(u) and math.isnan(v)
                d = 0.0 if both_nan or u == v else abs(u - v)
                if d > tol or (math.isnan(d) and not both_nan):
                    diffs.append(dict(file=name, row=i + 2, column=col, key=key,
                                      original=x[col], cpu=y[col], abs_diff=d))
            elif x[col] != y[col]:
                diffs.append(dict(file=name, row=i + 2, column=col, key=key,
                                  original=x[col], cpu=y[col], abs_diff=""))
    return dict(rows=len(a), numeric_cells=numeric, cells_outside_tol=len(diffs)), diffs


def revised(name, exported_sha, protocol_dir, spec):
    """True if a protocol file differs from the export only by a recorded class_map revision."""
    if name == "class_map.csv":
        return class_map_matches(exported_sha, protocol_dir / name, spec)
    if name == "protocol.json":  # the same file without the revision record
        rest = {k: v for k, v in spec.items() if k != "class_map_revisions"}
        text = json.dumps(rest, ensure_ascii=False, indent=2) + "\n"
        return hashlib.sha256(text.encode("utf-8")).hexdigest() == exported_sha
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--original", type=Path, required=True)
    ap.add_argument("--run", action="append", type=Path, required=True)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--tol", type=float, default=1e-10)
    a = ap.parse_args()
    cpu = a.output / "cpu"
    if cpu.exists():
        raise FileExistsError(f"{cpu} exists; use a new output folder")
    a.output.mkdir(parents=True, exist_ok=True)
    report = {}

    runs = [load_run(r) for r in a.run]
    first = runs[0]
    report["runs"] = {r.path.name: {"images": len(r.image_ids),
                                    "files": {p.name: sha256(p) for p in sorted(r.path.iterdir())}}
                      for r in runs}
    for r in runs[1:]:
        for field in ("image_ids", "class_ids"):
            if getattr(r, field) != getattr(first, field):
                raise ValueError(f"{r.path.name}: {field} differ from {first.path.name}")
        if [im["sha256"] for im in r.info["images"]] != [im["sha256"] for im in first.info["images"]]:
            raise ValueError(f"{r.path.name}: image hashes differ")
        if (r.labels != first.labels).any() or r.extra["household"] != first.extra["household"]:
            raise ValueError(f"{r.path.name}: labels or households differ")
        if [p["prompts"] for p in r.prompts] != [p["prompts"] for p in first.prompts]:
            raise ValueError(f"{r.path.name}: prompts differ")
    report["runs_aligned"] = True

    fit = json.loads((a.original / "fit.json").read_text())
    if list(fit["runs"]) != [r.path.name for r in runs]:
        raise ValueError(f"Run order differs from the export: {list(fit['runs'])}")
    current = load_protocol(a.protocol)["files"]
    exported = fit["protocol"]["files"]
    spec = load_protocol(a.protocol)["spec"]
    report["protocol_hashes"] = {
        k: {"export": exported.get(k), "current": current.get(k),
            "match": exported.get(k) == current.get(k) or
            revised(k, exported.get(k), a.protocol, spec)}
        for k in sorted(set(exported) | set(current))}

    cmd = ["vlm-probe", "analyze", *[x for r in a.run for x in ("--run", str(r))],
           "--protocol", str(a.protocol), "--output", str(cpu)]
    with open(a.output / "analyze.log", "w") as log:
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT,
                       env={**os.environ, "MPLBACKEND": "Agg"})
    report["command"] = " ".join(cmd)

    all_diffs, tables = [], {}
    for name in TABLES:
        tables[name], diffs = compare(name, a.original / name, cpu / name, a.tol)
        all_diffs += diffs
    with open(a.output / "diffs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "row", "column", "key", "original", "cpu",
                                          "abs_diff"])
        w.writeheader()
        w.writerows(all_diffs)
    numeric = [d for d in all_diffs if d["abs_diff"] != ""]
    worst = max(numeric, key=lambda d: d["abs_diff"], default=None)
    report.update(
        tolerance=a.tol, tables=tables,
        text_cells_differing=sum(d["abs_diff"] == "" for d in all_diffs),
        numeric_cells_outside_tol=len(numeric),
        max_abs_diff=None if worst is None else worst["abs_diff"], worst_cell=worst,
        environment={"platform": platform.platform(), "machine": platform.machine(),
                     "python": sys.version.split()[0],
                     **{p: importlib.metadata.version(p) for p in ("numpy", "scipy")}},
        git=git_state())
    (a.output / "verification.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps({k: report[k] for k in ("runs_aligned", "tables", "text_cells_differing",
                                             "numeric_cells_outside_tol", "max_abs_diff",
                                             "worst_cell")}, indent=1, ensure_ascii=False))
    print("protocol hashes match:", all(v["match"] for v in report["protocol_hashes"].values()))


if __name__ == "__main__":
    main()
