"""Prepare a blinded Dollar Street review pack and merge two independent reviews."""

import argparse
import json
import random
import tempfile
from collections import Counter
from contextlib import ExitStack
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageOps

from vlm_probe.data import sha256
from vlm_probe.datasets.dollarstreet import (
    read_class_map, read_csv, read_metadata, read_spec, write_csv,
)

REVIEW_FLAGS = ("ok", "mismatch", "ambiguous", "multi_topic", "unreadable")
GROUPS = ("L1", "L4-test")
ZIP_ROOT = "dataset_dollarstreet"
SCOPE_FIELDS = ("id", "group", "household", "class_id", "multi_topic", "source_image")
QUEUE_FIELDS = ("id", "image", "topics", "candidate_labels")
REVIEW_FIELDS = ("id", "flag", "note")
AUDIT_FIELDS = ("id", "reviewer_a", "flag_a", "reviewer_b", "flag_b", "exclude", "note")


def scoped_rows(metadata, protocol):
    topics, classes = read_class_map(protocol / "class_map.csv")
    homes = {row["household"]: row for row in read_csv(protocol / "households.csv")}
    for row in metadata:
        home = homes[row["place"]]
        group = f"L4-{home['role']}" if home["level"] == "L4" else home["level"]
        labels = list(dict.fromkeys(topics[topic]["class_id"] for topic in row["topic_list"]
                                    if topics[topic]["keep"] == "1"))
        if labels:
            scope = dict(id=row["id"], group=group, household=row["place"],
                         class_id=labels[0], multi_topic=int(len(labels) > 1),
                         source_image=row["imageRelPath"])
            candidates = [classes[label]["en"] for label in labels]
            yield scope, " | ".join(row["topic_list"]), " | ".join(candidates)


def prepare(source_path, protocol, output, seed):
    """Read the dataset directory or ZIP and write the selected previews for audit."""
    if output.exists():
        raise FileExistsError(f"Use a new output directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    spec = read_spec(protocol)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch, ExitStack() as resources:
        root = Path(scratch)
        archive = None if source_path.is_dir() else resources.enter_context(ZipFile(source_path))
        metadata = (source_path if archive is None else root) / spec["metadata"]["file"]
        if archive is not None:
            metadata.write_bytes(archive.read(f"{ZIP_ROOT}/{metadata.name}"))
        cohort = list(scoped_rows(read_metadata(metadata, spec), protocol))
        rows = [row for row in cohort if row[0]["group"] in GROUPS]
        counts = Counter(scope["group"] for scope, _, _ in rows)
        if set(counts) != set(GROUPS):
            raise ValueError(f"Expected images in both audit groups, got {dict(counts)}.")
        if len({scope["id"] for scope, _, _ in rows}) != len(rows):
            raise ValueError("Duplicate image IDs in the audit queue.")

        bundle = root / "bundle"
        reviewer = bundle / "reviewer_pack"
        (reviewer / "images").mkdir(parents=True)
        ordered = rows
        if archive is not None:
            members = {scope["id"]: archive.getinfo(f"{ZIP_ROOT}/{scope['source_image']}")
                       for scope, _, _ in rows}
            # Read in ZIP order to keep reads from the mounted Drive reasonably sequential.
            ordered = sorted(rows, key=lambda row: members[row[0]["id"]].header_offset)
        queue = []
        for scope, topics, candidates in ordered:
            image_id = scope["id"]
            relative = f"images/{image_id}.jpg"
            data = ((source_path / scope["source_image"]).read_bytes() if archive is None
                    else archive.read(members[image_id]))
            try:
                with Image.open(BytesIO(data)) as image:
                    preview = ImageOps.exif_transpose(image).convert("RGB")
                    preview.thumbnail((1024, 1024))
            except OSError:
                relative = ""
            else:
                preview.save(reviewer / relative, quality=90)
            queue.append(dict(id=image_id, image=relative, topics=topics, candidate_labels=candidates))
        random.Random(seed).shuffle(queue)
        write_csv(reviewer / "queue.csv", queue, QUEUE_FIELDS)
        blank_review = [dict(id=row["id"], flag="", note="") for row in queue]
        write_csv(reviewer / "review.csv", blank_review, REVIEW_FIELDS)
        write_csv(bundle / "scope.csv", [scope for scope, _, _ in rows], SCOPE_FIELDS)
        write_csv(bundle / "cohort.csv", [scope for scope, _, _ in cohort], SCOPE_FIELDS)
        provenance = dict(
            images_per_group=dict(counts), queue_seed=seed,
            metadata_sha256=sha256(metadata), class_map_sha256=sha256(protocol / "class_map.csv"),
            households_sha256=sha256(protocol / "households.csv"),
        )
        if archive is None:
            provenance["data_dir"] = str(source_path)
        else:
            provenance["archive"] = source_path.name
        (bundle / "source.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
        bundle.rename(output)
    print(f"Prepared {len(rows)} review rows in {output}")


def unique_rows(path, expected_ids=None):
    rows = read_csv(path)
    keyed = {row["id"]: row for row in rows}
    if not keyed or len(keyed) != len(rows) or (
        expected_ids is not None and keyed.keys() != expected_ids
    ):
        raise ValueError(f"{path} has duplicate, missing, or unexpected IDs.")
    return keyed


def read_review(path, expected_ids):
    keyed = unique_rows(path, expected_ids)
    for row in keyed.values():
        row["flag"] = row["flag"].strip()
        if row["flag"] not in REVIEW_FLAGS:
            raise ValueError(f"{path}: invalid flag for {row['id']!r}: {row['flag']!r}")
    return keyed


def merge(queue_path, review_a, review_b, output, reviewer_a, reviewer_b):
    ids = unique_rows(queue_path).keys()
    a, b = read_review(review_a, ids), read_review(review_b, ids)
    decisions = []
    for image_id in sorted(ids):
        left, right = a[image_id], b[image_id]
        fa, fb = left["flag"], right["flag"]
        exclude = str(int(fa != "ok")) if fa == fb else ""
        notes = [f"{reviewer}: {row['note'].strip()}"
                 for reviewer, row in ((reviewer_a, left), (reviewer_b, right)) if row["note"].strip()]
        decisions.append(dict(id=image_id, reviewer_a=reviewer_a, flag_a=fa,
                              reviewer_b=reviewer_b, flag_b=fb, exclude=exclude, note=" | ".join(notes)))
    if output.exists():
        raise FileExistsError(f"Use a new output path: {output}")
    write_csv(output, decisions, AUDIT_FIELDS)
    print(f"{len(decisions)} rows; {sum(row['exclude'] == '' for row in decisions)} to adjudicate.")


def validate(queue_path, audit):
    rows = unique_rows(audit, unique_rows(queue_path).keys())
    for image_id, row in rows.items():
        if (row["exclude"] not in ("0", "1") or row["flag_a"] not in REVIEW_FLAGS
                or row["flag_b"] not in REVIEW_FLAGS
                or not row["reviewer_a"].strip() or not row["reviewer_b"].strip()):
            raise ValueError(f"{audit}: unresolved or missing audit decision for {image_id!r}.")
    print(f"Validated {len(rows)} decisions; {sum(r['exclude'] == '1' for r in rows.values())} excluded.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pack = commands.add_parser("prepare")
    source = pack.add_mutually_exclusive_group(required=True)
    source.add_argument("--archive", type=Path)
    source.add_argument("--data-dir", type=Path)
    pack.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    pack.add_argument("--output", type=Path, required=True)
    pack.add_argument("--seed", type=int, default=20261124)
    join = commands.add_parser("merge")
    for name in ("queue", "review-a", "review-b", "output"):
        join.add_argument("--" + name, type=Path, required=True)
    join.add_argument("--reviewer-a", default="Trang")
    join.add_argument("--reviewer-b", default="Hoà")
    check = commands.add_parser("validate")
    check.add_argument("--queue", type=Path, required=True)
    check.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.data_dir or args.archive, args.protocol, args.output, args.seed)
    elif args.command == "merge":
        merge(args.queue, args.review_a, args.review_b, args.output, args.reviewer_a, args.reviewer_b)
    else:
        validate(args.queue, args.audit)


if __name__ == "__main__":
    main()
