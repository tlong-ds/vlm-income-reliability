"""Check that `vlm-probe dollarstreet-dedup` reproduces the E1 cohort files of the Kaggle v4 run.

The Kaggle run (notebook ltl1603/dollar-street-e1, version 4, code c9bdfa1) built the manifest from
images_v2.csv and the class map, then removed repeated image bytes, keeping 5,171 of 5,210 ids.
This check rebuilds the 5,210-row manifest without the image files:

  id, label, household  from images_v2.csv and class_map.csv, in `dollarstreet-manifest` order;
  sha256                from run.json for the 5,171 kept images, and from duplicate_content.csv for
                        the 39 removed ones (their files are not in the run).

It then applies `remove_duplicate_content` and requires (1) duplicate_content.csv and
cohort_flow.json equal to the exported files byte for byte, (2) the kept ids, in order, equal to
the run's images, and (3) every removed duplicate to carry the sha256 that run.json records for its
kept copy, which ties those hashes to files that were actually embedded. Labels, households,
reasons and kept ids come from the metadata, not from duplicate_content.csv; only the 39 hashes do.

    uv run --locked python experiments/e1_core/workflows/e1_dedup_check.py \
        --metadata data/raw/dollarstreet/images_v2.csv --output <new folder>
"""
import argparse
import csv
import json
from pathlib import Path

from vlm_probe.datasets.dollarstreet import (
    read_class_map, read_metadata, read_spec, remove_duplicate_content, write_csv,
)

EXPORT = Path("outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--metadata", type=Path, default=Path("data/raw/dollarstreet/images_v2.csv"))
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--export", type=Path, default=EXPORT, help="Kaggle v4 export folder")
    ap.add_argument("--run", type=Path,
                    default=EXPORT / "runs" / "siglip2_b16__dollarstreet__en3" / "run.json")
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)

    spec = read_spec(a.protocol)
    topics, _ = read_class_map(a.protocol / "class_map.csv")
    key = spec["metadata"]["household"]
    run = json.loads(a.run.read_text(encoding="utf-8"))
    kept = {r["id"]: r for r in run["images"]}
    with (a.export / "duplicate_content.csv").open(newline="", encoding="utf-8") as f:
        removed_hash = {r["id"]: r["sha256"] for r in csv.DictReader(f)}

    rows = []
    for r in read_metadata(a.metadata, spec):  # same filter and order as build_manifest
        labels = list(dict.fromkeys(topics[t]["class_id"] for t in r["topic_list"]
                                    if topics[t]["keep"] == "1"))
        if not labels:
            continue
        image = kept.get(r["id"])
        if image is not None and (image["label"], image["household"]) != (labels[0], r[key]):
            raise ValueError(f"{r['id']}: run.json label or household differs from the metadata")
        digest = image["sha256"] if image is not None else removed_hash.get(r["id"])
        if digest is None:
            raise ValueError(f"{r['id']} is neither in the run nor in duplicate_content.csv")
        rows.append(dict(id=r["id"], label=labels[0], household=r[key], sha256=digest))

    manifest = a.output / "manifest.csv"
    write_csv(manifest, rows)
    summary = remove_duplicate_content(manifest, a.output)

    checks = {
        "duplicate_content.csv equals the export":
            (a.output / "duplicate_content.csv").read_bytes()
            == (a.export / "duplicate_content.csv").read_bytes(),
        "cohort_flow.json equals the export":
            (a.output / "cohort_flow.json").read_bytes() == (a.export / "cohort_flow.json").read_bytes(),
        "kept ids equal run.json images, in order":
            [r["id"] for r in csv.DictReader(manifest.open(newline="", encoding="utf-8"))]
            == [r["id"] for r in run["images"]],
    }
    with (a.output / "duplicate_content.csv").open(newline="", encoding="utf-8") as f:
        duplicates = [r for r in csv.DictReader(f) if r["reason"] == "duplicate"]
    checks["removed duplicates share the run's hash of their kept copy"] = all(
        kept[r["kept_id"]]["sha256"] == r["sha256"] for r in duplicates)
    print(json.dumps(summary))
    for name, ok in checks.items():
        print(f"{'OK  ' if ok else 'FAIL'} {name}")
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
