import csv
import json

import pytest
from PIL import Image

from vlm_probe.data import read_manifest
from vlm_probe.datasets.dollarstreet import (
    build_manifest, copy_images, households, read_csv, read_metadata, remove_duplicate_content,
    write_parquet_images, write_protocol_tables,
)

FIELDS = ("id", "country.name", "country.id", "region.id", "type", "imageRelPath", "topics",
          "place", "income")


def spec(**splits):
    return dict(metadata=dict(file="images_v2.csv", type="image", household="place"),
                income_levels=dict(unit="household", quantiles=[0.5], labels=["L1", "L2"]),
                splits=dict(source="L2", roles={"dev": .5, "calib": .25, "test": .25},
                            stratify="region", seed=3, **splits))


@pytest.fixture
def raw(tmp_path):
    rows = []
    for h in range(8):  # incomes 10..80; L2 = the 4 richest households
        for i, topics in enumerate(["Bed", "Toilet,Bed", "Visit"]):
            rows.append({"id": f"h{h}i{i}", "country.name": f"C{h % 3}", "country.id": "c",
                         "region.id": "as" if h % 2 else "af", "type": "image",
                         "imageRelPath": f"assets/h{h}i{i}.jpg", "topics": topics,
                         "place": f"home{h}", "income": str(10 * (h + 1))})
    rows.append(dict(rows[0], id="video", type="video"))
    path = tmp_path / "images_v2.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    for k, r in enumerate(rows[:-1]):  # distinct pixels per image; the video has no file
        image = tmp_path / "ds" / r["imageRelPath"]
        image.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (8, 8), (k * 10, 0, 7)).save(image)
    protocol = tmp_path / "protocol"
    protocol.mkdir()
    (protocol / "protocol.json").write_text(json.dumps(spec()))
    return path, protocol


def test_levels_are_household_quantiles_and_roles_only_split_the_source(raw):
    path, _ = raw
    rows = read_metadata(path, spec())
    assert len(rows) == 24 and rows[1]["topic_list"] == ["Toilet", "Bed"]  # video skipped
    info, cuts = households(rows, spec())
    assert cuts == [45.0]
    assert [info[f"home{h}"]["level"] for h in range(8)] == ["L1"] * 4 + ["L2"] * 4
    assert {info[f"home{h}"]["role"] for h in range(4)} == {"target"}
    # 2 source households per region: bounds round to [1, 2, 2] -> one dev and one calib each
    roles = {h: info[f"home{h}"]["role"] for h in range(4, 8)}
    assert sorted(roles.values()) == ["calib", "calib", "dev", "dev"]
    assert {roles[4], roles[6]} == {roles[5], roles[7]} == {"dev", "calib"}
    again, _ = households(rows, spec())
    assert again == info  # seeded: same roles every time


def test_metadata_hash_is_enforced(raw):
    path, _ = raw
    bad = spec()
    bad["metadata"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="sha256"):
        read_metadata(path, bad)


def test_class_map_draft_is_not_overwritten_and_must_be_decided(raw, tmp_path):
    path, protocol = raw
    result = write_protocol_tables(path, protocol)
    assert result["class_map_draft_written"] and result["topics"] == 3
    stats = {r["topic"]: r for r in read_csv(protocol / "topic_stats.csv")}
    assert stats["Bed"]["images"] == "16" and stats["Bed"]["households_L1"] == "4"
    with pytest.raises(ValueError, match="lack keep"):
        build_manifest(path, tmp_path / "ds", protocol, tmp_path / "m")
    cmap = read_csv(protocol / "class_map.csv")
    for r in cmap:
        r["keep"] = "0" if r["topic"] == "Visit" else "1"
    with (protocol / "class_map.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cmap[0]))
        w.writeheader()
        w.writerows(cmap)
    assert not write_protocol_tables(path, protocol)["class_map_draft_written"]
    assert read_csv(protocol / "class_map.csv") == cmap


def decide(protocol, merge=False):
    rows = [dict(topic="Bed", class_id="bed", en="bed", vi="giường", keep="1", reason=""),
            dict(topic="Toilet", class_id="bed" if merge else "toilet",
                 en="bed" if merge else "toilet", vi="giường" if merge else "", keep="1",
                 reason=""),
            dict(topic="Visit", class_id="visit", en="visit", vi="", keep="1" if merge else "0",
                 reason="event")]
    with (protocol / "class_map.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def test_manifest_flags_multi_topic_and_validates(raw, tmp_path):
    path, protocol = raw
    decide(protocol)
    manifest = build_manifest(path, tmp_path / "ds", protocol, tmp_path / "m")
    classes, rows = read_manifest(manifest)
    assert [c["id"] for c in classes] == ["bed", "toilet"] and "vi" not in classes[1]
    assert len(rows) == 16  # Visit-only images dropped
    multi = {r["id"]: r for r in rows}["h0i1"]
    assert (multi["label"], multi["all_labels"], multi["multi_topic"]) == ("toilet",
                                                                          "toilet|bed", "1")
    assert multi["household"] == "home0" and "split" not in multi
    source = json.loads((tmp_path / "m" / "source.json").read_text())
    assert source["skipped_no_kept_topic"] == 8 and source["missing"] == []


def test_merged_topics_are_not_multi_topic_and_missing_files_fail(raw, tmp_path):
    path, protocol = raw
    decide(protocol, merge=True)
    _, rows = read_manifest(build_manifest(path, tmp_path / "ds", protocol, tmp_path / "m"))
    assert {r["multi_topic"] for r in rows} == {"0"}
    (tmp_path / "ds" / "assets" / "h0i0.jpg").unlink()
    with pytest.raises(FileNotFoundError, match="1 images missing"):
        build_manifest(path, tmp_path / "ds", protocol, tmp_path / "m2")
    assert not (tmp_path / "m2").exists()
    build_manifest(path, tmp_path / "ds", protocol, tmp_path / "m3", allow_missing=True)
    assert json.loads((tmp_path / "m3" / "source.json").read_text())["missing"] == ["h0i0"]


def test_fixed_gapminder_style_edges(raw):
    path, _ = raw
    fixed = spec()
    fixed["income_levels"] = dict(unit="household", edges=[30, 60], labels=["L1", "L2", "L3"])
    fixed["splits"]["source"] = "L3"
    rows = read_metadata(path, fixed)
    info, cuts = households(rows, fixed)
    assert cuts == [30.0, 60.0]  # income 30 is already L2: income >= edge moves up
    assert [info[f"home{h}"]["level"] for h in range(8)] == ["L1", "L1", "L2", "L2", "L2",
                                                             "L3", "L3", "L3"]
    fixed["income_levels"]["edges"] = [60, 30]
    with pytest.raises(ValueError, match="increase"):
        households(rows, fixed)


def test_parquet_images_are_written_as_original_bytes(raw, tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    path, _ = raw
    meta = {r["id"]: r for r in read_metadata(path, spec())}
    table = pa.table({"id": ["h0i0", "h1i2", "video"],
                      "image": [{"bytes": b"\xff\xd8\xffA", "path": "a.jpg"},
                                {"bytes": b"\xff\xd8\xffBB", "path": None},
                                {"bytes": b"x", "path": None}]})
    pq.write_table(table, tmp_path / "shard.parquet", row_group_size=2)
    counts = dict(written=0, present=0, not_in_metadata=0)
    root = tmp_path / "hf"
    write_parquet_images(pq.ParquetFile(tmp_path / "shard.parquet"), meta, root, counts)
    assert counts == dict(written=2, present=0, not_in_metadata=1)
    assert (root / "assets/h1i2.jpg").read_bytes() == b"\xff\xd8\xffBB"
    write_parquet_images(pq.ParquetFile(tmp_path / "shard.parquet"), meta, root, counts)
    assert counts["present"] == 2 and counts["written"] == 2


def test_remove_duplicate_content_keeps_one_copy_and_drops_conflicts(tmp_path):
    rows = [  # b repeats a (same home, same label); c and d share bytes but disagree on the home
        dict(id="b", label="stove", household="h1", sha256="A"),
        dict(id="a", label="stove", household="h1", sha256="A"),
        dict(id="c", label="toy", household="h2", sha256="B"),
        dict(id="d", label="toy", household="h3", sha256="B"),
        dict(id="e", label="toy", household="h3", sha256="C"),
    ]
    manifest = tmp_path / "manifest.csv"
    with manifest.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (tmp_path / "source.json").write_text(json.dumps({"images": 5}))

    summary = remove_duplicate_content(manifest)

    assert summary == dict(selected_ids=5, retained_ids=2, excluded_ids=3, conflicting_ids=2)
    assert [r["id"] for r in read_csv(manifest)] == ["a", "e"]
    removed = {r["id"]: (r["kept_id"], r["reason"]) for r in read_csv(tmp_path / "duplicate_content.csv")}
    assert removed == {"b": ("a", "duplicate"), "c": ("", "conflicting_metadata"),
                       "d": ("", "conflicting_metadata")}
    assert json.loads((tmp_path / "cohort_flow.json").read_text()) == summary
    source = json.loads((tmp_path / "source.json").read_text())
    assert source["images"] == 2 and source["duplicate_content"] == summary
    with pytest.raises(FileExistsError):  # a second pass would erase the record of removed ids
        remove_duplicate_content(manifest)


def test_copy_images_takes_only_kept_topics(raw, tmp_path):
    path, protocol = raw
    decide(protocol)
    root = tmp_path / "copy"
    assert copy_images(path, protocol, tmp_path / "ds", root) == dict(written=16, present=0)
    assert not (root / "assets" / "h0i2.jpg").exists()  # Visit only: not kept
    assert (root / "assets/h3i1.jpg").read_bytes() == (tmp_path / "ds/assets/h3i1.jpg").read_bytes()
    assert copy_images(path, protocol, tmp_path / "ds", root) == dict(written=0, present=16)


def test_dedup_writes_the_pre_dedup_cohort_table(raw, tmp_path):
    path, protocol = raw
    write_protocol_tables(path, protocol)
    decide(protocol)
    manifest = build_manifest(path, tmp_path / "ds", protocol, tmp_path / "m")
    remove_duplicate_content(manifest, tmp_path / "report", protocol)
    table = (tmp_path / "report" / "cohort_pre_dedup.csv").read_text()
    info = {h["household"]: h for h in read_csv(protocol / "households.csv")}
    groups = sorted({h["level"] if h["role"] == "target" else f"{h['level']}-{h['role']}"
                     for h in info.values()})
    rows = read_csv(tmp_path / "report" / "cohort_pre_dedup.csv")
    assert table.startswith("group,images,households,classes,multi_topic\n")
    assert [r["group"] for r in rows] == groups
    assert sum(int(r["images"]) for r in rows) == 16  # counted before any removal
    assert sum(int(r["multi_topic"]) for r in rows) == 8 and rows[0]["group"] == "L1"
    assert rows[0] == dict(group="L1", images="8", households="4", classes="2", multi_topic="4")


def test_class_map_revision_accepts_only_unchanged_decisions(raw, tmp_path):
    from vlm_probe.data import sha256
    from vlm_probe.datasets.dollarstreet import class_map_decisions_sha256, class_map_matches

    _, protocol = raw
    decide(protocol)
    cmap = protocol / "class_map.csv"
    old = sha256(cmap)
    spec = {"class_map_revisions": {old: {"decisions_sha256": class_map_decisions_sha256(cmap)}}}
    rows = read_csv(cmap)
    for r in rows:
        r["reason"] = "translated note"
    with cmap.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert sha256(cmap) != old and class_map_matches(old, cmap, spec)
    assert not class_map_matches(old, cmap, {})  # without the recorded revision
    rows[0]["keep"] = "0"  # a decision changes: the old runs no longer fit
    with cmap.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert not class_map_matches(old, cmap, spec)
