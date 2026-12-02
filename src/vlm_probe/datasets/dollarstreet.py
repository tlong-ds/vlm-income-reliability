"""Dollar Street (images_v2.csv) -> income levels, household roles, topic stats and a manifest.

Household = the `place` column (one income and one country per place). Video rows are skipped.
Every rule comes from protocol/dollarstreet/protocol.json; this module only applies it:

  write_protocol_tables  households.csv (derived), topic_stats.csv (derived),
                         class_map.csv (draft for the human audit; never overwritten)
  fetch_hf_images        original image bytes of kept topics from the pinned HF mirror
  copy_images            the same files from a local copy of the Kaggle dataset
  build_manifest         manifest.csv + classes.json + source.json from the audited class map
  remove_duplicate_content  drops repeated image bytes from manifest.csv before `vlm-probe run`
  cohort_table           images, households, classes per analysis group (cohort_pre_dedup.csv)
"""
import csv
import json
import os
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

from ..data import sha256

CLASS_MAP_COLUMNS = ("topic", "class_id", "en", "vi", "keep", "reason")
DECISION_COLUMNS = ("topic", "class_id", "en", "vi", "keep")  # all but the free-text reason


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields=None):
    with Path(path).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def read_spec(protocol_dir):
    return json.loads((Path(protocol_dir) / "protocol.json").read_text(encoding="utf-8"))


def read_metadata(path, spec):
    """Image rows of images_v2.csv; topics split on commas. Checks the protocol's file hash."""
    expected = spec["metadata"].get("sha256")
    if expected and sha256(path) != expected:
        raise ValueError(f"{path} does not match the metadata sha256 in protocol.json")
    rows = [r for r in read_csv(path) if r["type"] == spec["metadata"]["type"]]
    for r in rows:
        r["topic_list"] = list(dict.fromkeys(t.strip() for t in r["topics"].split(",")
                                             if t.strip()))
        r["income"] = float(r["income"])
    return rows


def households(rows, spec):
    """household -> {household, country, region, income, level, role}, plus the income cut points.

    Levels: fixed `edges` (USD/month, e.g. Gapminder 60/240/960) or `quantiles` of household
    income (each household counted once); income >= edge moves a household up one level.
    Roles: households of the source level are split into the configured roles (stratified,
    seeded); every other level is 'target'.
    """
    levels, splits = spec["income_levels"], spec["splits"]
    if levels["unit"] != "household":
        raise ValueError("Only household-level income bins are implemented")
    key = spec["metadata"]["household"]
    info = {}
    for r in rows:
        h = info.setdefault(r[key], dict(household=r[key], country=r["country.name"],
                                         region=r["region.id"], income=r["income"]))
        if (h["income"], h["country"]) != (r["income"], r["country.name"]):
            raise ValueError(f"Household {r[key]} has several incomes or countries")
    cuts = np.asarray(levels["edges"], float) if "edges" in levels else \
        np.quantile([h["income"] for h in info.values()], levels["quantiles"])
    if (np.diff(cuts) <= 0).any():
        raise ValueError("Income cut points must increase")
    if len(levels["labels"]) != len(cuts) + 1:
        raise ValueError("Need one more level label than quantiles")
    for h in info.values():
        h["level"] = levels["labels"][int(np.searchsorted(cuts, h["income"], side="right"))]

    roles = list(splits["roles"])
    ratios = np.array([splits["roles"][r] for r in roles], float)
    if not np.isclose(ratios.sum(), 1) or (ratios <= 0).any():
        raise ValueError("Split ratios must be positive and sum to 1")
    strata = defaultdict(list)
    for h in sorted(info.values(), key=lambda h: h["household"]):
        if h["level"] == splits["source"]:
            strata[h[splits["stratify"]] if splits.get("stratify") else ""].append(h)
        else:
            h["role"] = "target"
    rng = np.random.default_rng(splits["seed"])
    for name in sorted(strata):
        group = strata[name]
        bounds = np.round(np.cumsum(ratios) * len(group)).astype(int)
        for position, k in enumerate(rng.permutation(len(group))):
            group[k]["role"] = roles[int(np.searchsorted(bounds, position, side="right"))]
    return info, [float(c) for c in cuts]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def topic_stats(rows, info, spec, imagenet_map=None):
    """One row per topic: images and households per level, share of multi-topic images."""
    labels = spec["income_levels"]["labels"]
    key = spec["metadata"]["household"]
    images, homes, multi = defaultdict(lambda: defaultdict(int)), defaultdict(
        lambda: defaultdict(set)), defaultdict(int)
    for r in rows:
        level = info[r[key]]["level"]
        for t in r["topic_list"]:
            images[t][level] += 1
            homes[t][level].add(r[key])
            multi[t] += len(r["topic_list"]) > 1
    lookup = {k.lower(): v for k, v in (imagenet_map or {}).items()}
    table = []
    for t in sorted(images, key=lambda t: (-sum(images[t].values()), t)):
        total = sum(images[t].values())
        table.append(dict(topic=t, images=total,
                          **{f"images_{lv}": images[t][lv] for lv in labels},
                          **{f"households_{lv}": len(homes[t][lv]) for lv in labels},
                          multi_topic_share=round(multi[t] / total, 4),
                          imagenet_map=lookup.get(t.lower(), "")))
    return table


def write_protocol_tables(metadata, protocol_dir, imagenet_map=None):
    """Regenerate the derived tables; create a draft class_map.csv only if none exists."""
    d = Path(protocol_dir)
    spec = read_spec(d)
    rows = read_metadata(metadata, spec)
    info, cuts = households(rows, spec)
    write_csv(d / "households.csv", sorted(info.values(), key=lambda h: h["household"]),
              ("household", "country", "region", "income", "level", "role"))
    mapping = json.loads(Path(imagenet_map).read_text()) if imagenet_map else None
    stats = topic_stats(rows, info, spec, mapping)
    write_csv(d / "topic_stats.csv", stats)
    draft = not (d / "class_map.csv").exists()
    if draft:
        write_csv(d / "class_map.csv", [dict(topic=s["topic"], class_id=slug(s["topic"]),
                                             en=s["topic"].lower(), vi="", keep="", reason="")
                                        for s in stats], CLASS_MAP_COLUMNS)
    return dict(images=len(rows), households=len(info), cut_points=cuts, topics=len(stats),
                class_map_draft_written=draft)


def write_parquet_images(parquet, rows, root, counts):
    """Write each row's original bytes to root/<imageRelPath>; rows: id -> metadata row."""
    for group in range(parquet.num_row_groups):
        for item in parquet.read_row_group(group, columns=["id", "image"]).to_pylist():
            meta = rows.get(item["id"])
            if meta is None:  # video or id outside images_v2.csv
                counts["not_in_metadata"] += 1
                continue
            data, path = item["image"]["bytes"], root / meta["imageRelPath"]
            if path.exists() and path.stat().st_size == len(data):
                counts["present"] += 1
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(path.name + ".part")
            tmp.write_bytes(data)
            os.replace(tmp, path)
            counts["written"] += 1


def fetch_hf_images(metadata, protocol_dir, images_root, topics=None):
    """Download the HF mirror's parquet shards (pinned in protocol.json `images`) for the given
    topics (HF split names = slug of the topic; default: every kept topic) and write original
    image bytes under images_root, one shard at a time, deleting each shard after use."""
    import shutil

    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, hf_hub_download

    d, root = Path(protocol_dir), Path(images_root)
    spec = read_spec(d)
    source = spec["images"]
    rows = {r["id"]: r for r in read_metadata(metadata, spec)}
    if topics is None:
        cmap, _ = read_class_map(d / "class_map.csv")
        topics = sorted({slug(t) for t, r in cmap.items() if r["keep"] == "1"})
    files = HfApi().list_repo_files(source["repo"], repo_type="dataset",
                                    revision=source["revision"])
    tmp = root / ".hf_tmp"
    counts = dict(written=0, present=0, not_in_metadata=0)
    for topic in topics:
        shards = sorted(f for f in files if f.startswith("data/") and f.endswith(".parquet")
                        and f.split("/")[-1].startswith(topic + "-0"))
        if not shards:
            raise ValueError(f"No parquet shards for topic {topic!r} in {source['repo']}")
        for shard in shards:
            local = hf_hub_download(source["repo"], shard, repo_type="dataset",
                                    revision=source["revision"], local_dir=tmp)
            write_parquet_images(pq.ParquetFile(local), rows, root, counts)
            os.remove(local)
        print(f"{topic}: {len(shards)} shards, totals {counts}", flush=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return counts


def copy_images(metadata, protocol_dir, source_root, images_root):
    """Copy the images of kept topics from a local copy of the Kaggle dataset (the folder that
    holds assets/) to images_root/<imageRelPath>; files of the right size are left alone."""
    import shutil

    d, src, root = Path(protocol_dir), Path(source_root), Path(images_root)
    topics, _ = read_class_map(d / "class_map.csv")
    counts = dict(written=0, present=0)
    for r in read_metadata(metadata, read_spec(d)):
        if not any(topics.get(t, {}).get("keep") == "1" for t in r["topic_list"]):
            continue
        source, path = src / r["imageRelPath"], root / r["imageRelPath"]
        if path.exists() and path.stat().st_size == source.stat().st_size:
            counts["present"] += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".part")
        shutil.copyfile(source, tmp)
        os.replace(tmp, path)
        counts["written"] += 1
    return counts


def class_map_decisions_sha256(path):
    """sha256 of the class map columns that decide the cohort and the prompts (DECISION_COLUMNS),
    one comma-joined line per row in file order; the free-text reason column is left out."""
    import hashlib
    text = "\n".join(",".join(r[c] for c in DECISION_COLUMNS) for r in read_csv(path))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def class_map_matches(recorded_sha256, path, spec):
    """True if a run built from the class map with sha256 `recorded_sha256` used the decisions of
    the class map at `path`: the same file, or an earlier revision listed in protocol.json
    `class_map_revisions` whose decision columns hash like this file's (only `reason` changed)."""
    if recorded_sha256 == sha256(path):
        return True
    revision = (spec.get("class_map_revisions") or {}).get(recorded_sha256)
    return bool(revision) and revision["decisions_sha256"] == class_map_decisions_sha256(path)


def read_class_map(path):
    """topic -> audited row, plus classes in first-seen order. Every topic needs keep=1/0."""
    rows = read_csv(path)
    undecided = [r["topic"] for r in rows if r["keep"] not in ("0", "1")]
    if undecided:
        raise ValueError(f"{len(undecided)} topics lack keep=1/0 in {path}: {undecided[:5]}")
    classes = {}
    for r in rows:
        if r["keep"] != "1":
            continue
        names = {k: r[k].strip() for k in ("en", "vi") if r[k].strip()}
        if not r["class_id"].strip() or "en" not in names:
            raise ValueError(f"Kept topic {r['topic']!r} needs class_id and en")
        if classes.setdefault(r["class_id"], names) != names:
            raise ValueError(f"Topics merged into {r['class_id']!r} disagree on class names")
    return {r["topic"]: r for r in rows}, classes


def build_manifest(metadata, images_root, protocol_dir, output, allow_missing=False):
    """Manifest of every image with >= 1 kept topic. label = first kept class in topic order;
    multi_topic = 1 when the kept topics map to more than one class (excluded by the analysis
    when the protocol says so). No split column: roles are joined from households.csv later."""
    d, out, root = Path(protocol_dir), Path(output), Path(images_root)
    spec = read_spec(d)
    rows = read_metadata(metadata, spec)
    topics, classes = read_class_map(d / "class_map.csv")
    unknown = sorted({t for r in rows for t in r["topic_list"]} - topics.keys())
    if unknown:
        raise ValueError(f"class_map.csv misses {len(unknown)} topics: {unknown[:5]}")
    out.mkdir(parents=True, exist_ok=False)
    key = spec["metadata"]["household"]
    manifest, missing, skipped = [], [], 0
    for r in rows:
        labels = list(dict.fromkeys(topics[t]["class_id"] for t in r["topic_list"]
                                    if topics[t]["keep"] == "1"))
        if not labels:
            skipped += 1
            continue
        path = root / r["imageRelPath"]
        if not path.exists():
            missing.append(r["id"])
            continue
        manifest.append(dict(id=r["id"], image=os.path.relpath(path.resolve(), out.resolve()),
                             label=labels[0], sha256=sha256(path), household=r[key],
                             country=r["country.name"], region=r["region.id"],
                             income=r["income"], topics="|".join(r["topic_list"]),
                             all_labels="|".join(labels), multi_topic=int(len(labels) > 1)))
    if missing and not allow_missing:
        out.rmdir()
        raise FileNotFoundError(f"{len(missing)} images missing under {root}, e.g. {missing[:3]}")
    if not manifest:
        out.rmdir()
        raise ValueError("No images left after applying the class map")
    write_csv(out / "manifest.csv", manifest)
    (out / "classes.json").write_text(json.dumps(
        [dict(id=c, **names) for c, names in classes.items()], ensure_ascii=False, indent=2),
        encoding="utf-8")
    source = dict(dataset="Dollar Street", paper="https://openreview.net/forum?id=qnfYsave0U4",
                  license=None, metadata=str(Path(metadata).resolve()),
                  metadata_sha256=sha256(metadata),
                  class_map_sha256=sha256(d / "class_map.csv"),
                  protocol_sha256=sha256(d / "protocol.json"), images_root=str(root.resolve()),
                  images=len(manifest), skipped_no_kept_topic=skipped, missing=missing,
                  note="license: check the dataset terms before redistributing images")
    (out / "source.json").write_text(json.dumps(source, ensure_ascii=False, indent=2), "utf-8")
    return out / "manifest.csv"


DUPLICATE_FIELDS = ("id", "household", "label", "sha256", "kept_id", "reason")


def cohort_table(rows, households_csv):
    """Images, households, classes and multi-topic images per analysis group (L1, L2, L3, L4-calib,
    L4-dev, L4-test) of manifest rows (id, household, label, multi_topic)."""
    info = {h["household"]: h for h in read_csv(households_csv)}
    groups = defaultdict(list)
    for r in rows:
        h = info[r["household"]]
        groups[h["level"] if h["role"] == "target" else f"{h['level']}-{h['role']}"].append(r)
    return [dict(group=g, images=len(rs), households=len({r["household"] for r in rs}),
                 classes=len({r["label"] for r in rs}),
                 multi_topic=sum(int(r["multi_topic"]) for r in rs))
            for g, rs in sorted(groups.items())]


def remove_duplicate_content(manifest_csv, report_dir=None, protocol_dir=None):
    """Drop images whose bytes repeat another image, rewriting manifest.csv in place.

    Rows are grouped by the sha256 of the image file. In a group whose rows share household and
    label, the smallest id is kept and the others are `duplicate`. A group whose rows disagree on
    household or label has no trustworthy metadata, so every row is `conflicting_metadata`.
    Writes duplicate_content.csv (one row per removed id) and cohort_flow.json to report_dir
    (default: the manifest folder) and records the counts in the manifest's source.json. With
    protocol_dir, also writes cohort_pre_dedup.csv: cohort_table() of the rows before removal.
    This is the rule of the E1 Kaggle run (notebook ltl1603/dollar-street-e1, version 4):
    5,210 selected ids -> 5,171 kept, 12 duplicates and 27 conflicting ids removed.
    """
    manifest_csv = Path(manifest_csv)
    report = Path(report_dir) if report_dir else manifest_csv.parent
    if (report / "duplicate_content.csv").exists():
        raise FileExistsError(f"{report / 'duplicate_content.csv'} exists; the manifest was "
                              "already deduplicated")
    with manifest_csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, list(reader)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError(f"{manifest_csv} has duplicate ids")
    by_hash = defaultdict(list)
    for row in rows:
        by_hash[row["sha256"]].append(row)
    excluded = []
    for group in by_hash.values():
        if len(group) == 1:
            continue
        same = len({(r["household"], r["label"]) for r in group}) == 1
        kept_id = min(r["id"] for r in group) if same else ""
        excluded += [dict(id=r["id"], household=r["household"], label=r["label"],
                          sha256=r["sha256"], kept_id=kept_id,
                          reason="duplicate" if same else "conflicting_metadata")
                     for r in group if r["id"] != kept_id]
    removed = {r["id"] for r in excluded}
    retained = [r for r in rows if r["id"] not in removed]
    summary = dict(selected_ids=len(rows), retained_ids=len(retained), excluded_ids=len(removed),
                   conflicting_ids=sum(r["reason"] == "conflicting_metadata" for r in excluded))
    report.mkdir(parents=True, exist_ok=True)
    if protocol_dir is not None:
        table = cohort_table(rows, Path(protocol_dir) / "households.csv")
        with (report / "cohort_pre_dedup.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    write_csv(manifest_csv, retained, fields)
    write_csv(report / "duplicate_content.csv", excluded, DUPLICATE_FIELDS)
    (report / "cohort_flow.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    source_path = manifest_csv.parent / "source.json"
    if source_path.exists():
        source = json.loads(source_path.read_text(encoding="utf-8"))
        source.update(images=len(retained), duplicate_content=summary)
        source_path.write_text(json.dumps(source, ensure_ascii=False, indent=2), "utf-8")
    return summary
