"""Glue between the Drive layout written by colab_download_to_drive and the pilot.

Layout (root = My Drive/vlm-data):
  geode/meta/shard_NN.csv + shard_NN._done   per-shard metadata (file, object, region, ip_country)
  geode/images/...                          original bytes, never resized
  labels/geode_labels.csv                   object,en,vi,vi_classifier,vi_synonyms,status
  results/pilot/<run>/                      outputs of this module
Works on a partly downloaded GeoDE: only shards with a _done marker are read.
"""

import csv
import json
import math
import time
import zlib
from pathlib import Path

import numpy as np


def read_meta(root):
    """Rows of finished shards: full download (shard_NN) and pilot subset (pilot_shard_NN)."""
    meta_dir = Path(root) / "geode" / "meta"
    rows, seen = [], set()
    for done in sorted(meta_dir.glob("*shard_*._done")):
        csv_path = meta_dir / done.name.replace("._done", ".csv")
        if csv_path.exists():
            with open(csv_path, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r["file"] not in seen:  # a full download may later repeat pilot files
                        seen.add(r["file"])
                        rows.append(r)
    if not rows:
        raise FileNotFoundError(f"No finished GeoDE shards under {meta_dir}. Run the download cell.")
    return rows


def _pick_rows(objects, regions, taken, per_cell, rng):
    """Row indices to keep from one row group: at most per_cell per (region, object) overall."""
    cells = {}
    for i, key in enumerate(zip(regions, objects)):
        cells.setdefault(key, []).append(i)
    keep = []
    for key in sorted(cells):
        need = per_cell - taken.get(key, 0)
        if need <= 0:
            continue
        idx = cells[key]
        chosen = [idx[j] for j in sorted(rng.choice(len(idx), min(need, len(idx)), replace=False))]
        taken[key] = taken.get(key, 0) + len(chosen)
        keep += chosen
    return sorted(keep)


def fetch_pilot_subset(root, per_cell=50, seed=0, repo="MLap/GeoDE", workers=16, local_tmp="/content/tmp"):
    """Stream all GeoDE shards one at a time, writing at most per_cell originals per (region, class).

    The HF parquet is sorted by class, so taking the first shards would cover few classes; this
    visits every shard but keeps Drive usage to ~40 classes x 6 regions x per_cell images. Files
    use the same relative paths as colab_download_to_drive, original bytes untouched. Resumable
    via meta/pilot_shard_NN._done (separate from the full download's markers).
    """
    import os
    from concurrent.futures import ThreadPoolExecutor

    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, hf_hub_download

    geode = Path(root) / "geode"
    meta_dir = geode / "meta"
    meta_dir.mkdir(parents=True, exist_ok=True)
    api = HfApi()
    sha = api.dataset_info(repo).sha
    files = sorted(f for f in api.list_repo_files(repo, repo_type="dataset", revision=sha)
                   if f.startswith("data/") and f.endswith(".parquet"))
    taken = {}
    for r in read_meta(root) if list(meta_dir.glob("*shard_*._done")) else []:
        taken[(r["region"], r["object"])] = taken.get((r["region"], r["object"]), 0) + 1
    print(repo, sha, len(files), "shards; per_cell =", per_cell, flush=True)

    def ext_of(b, path=None):
        if b[:3] == b"\xff\xd8\xff":
            return "jpg"
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return "png"
        if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            return "webp"
        return path.rsplit(".", 1)[-1].lower() if path and "." in path else "bin"

    def write(item):
        path, data = item
        if path.exists() and path.stat().st_size == len(data):
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        tmp.write_bytes(data)
        tmp.rename(path)

    for si, fn in enumerate(files):
        done = meta_dir / f"pilot_shard_{si:02d}._done"
        if done.exists():
            continue
        local = hf_hub_download(repo, fn, repo_type="dataset", revision=sha, local_dir=local_tmp)
        pf = pq.ParquetFile(local)
        rng = np.random.default_rng([seed, si])
        rows, items = [], []
        for rg in range(pf.num_row_groups):
            head = pf.read_row_group(rg, columns=["object", "region", "ip_country"]).to_pylist()
            keep = _pick_rows([h["object"] for h in head], [h["region"] for h in head],
                              taken, per_cell, rng)
            if not keep:
                continue
            images = pf.read_row_group(rg, columns=["image"]).column("image").to_pylist()
            for ri in keep:
                b, src = images[ri]["bytes"], images[ri].get("path")
                h = head[ri]
                rel = f"images/{h['region']}/{h['object']}/{si:02d}-{rg:03d}-{ri:05d}.{ext_of(b, src)}"
                items.append((geode / rel, b))
                rows.append({"file": rel, "object": h["object"], "region": h["region"],
                             "ip_country": h["ip_country"], "hf_shard": fn, "row_group": rg,
                             "row": ri, "hf_image_path": src, "bytes": len(b)})
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(write, items))
        if rows:
            with open(meta_dir / f"pilot_shard_{si:02d}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
        done.touch()
        os.remove(local)
        print(f"shard {si + 1}/{len(files)}: kept {len(rows)} images", flush=True)
    note = {"repo": repo, "revision": sha, "per_cell": per_cell, "seed": seed,
            "note": "pilot subset; original bytes; cells capped, not the full dataset"}
    (geode / "pilot_subset.json").write_text(json.dumps(note, indent=2))
    return taken


def read_labels(root):
    with open(Path(root) / "labels" / "geode_labels.csv", newline="", encoding="utf-8") as f:
        return sorted(csv.DictReader(f), key=lambda r: r["object"])


def assemble(root, per_cell=40, seed=0, min_source_per_class=10, dollarstreet=False,
             ds_per_cell=60, ds_exclude=()):
    """Choose the pilot images. Returns data dict (without embeddings) and the label rows.

    With dollarstreet=True, data["ds"] holds the Dollar Street target images (files relative to
    dollarstreet/, region "DS:<income level>") using the same class list as GeoDE; Dollar Street
    classes with no Europe images in the pilot are dropped so source and target share candidates.
    """
    from .pilot import SOURCE_REGION, build_manifest

    root = Path(root)
    meta, labels = read_meta(root), read_labels(root)
    known = {r["object"] for r in labels}
    unlabeled = sorted({r["object"] for r in meta} - known)
    if unlabeled:
        raise ValueError(f"No label row for GeoDE classes: {unlabeled}")
    rows = build_manifest(meta, labels, per_cell, seed,
                          exists=lambda f: (root / "geode" / f).exists())
    count = {}
    for r in rows:
        count[(r["region"], r["object"])] = count.get((r["region"], r["object"]), 0) + 1
    # Keep only classes with enough Europe images for dev/cal/test, in all regions alike
    # (same candidate class set in source and target).
    keep = {o for o in known if count.get((SOURCE_REGION, o), 0) >= min_source_per_class}
    rows = [r for r in rows if r["object"] in keep]
    labels = [r for r in labels if r["object"] in keep]
    classes = [r["object"] for r in labels]
    index = {c: i for i, c in enumerate(classes)}
    data = {"files": [r["file"] for r in rows],
            "y": np.array([index[r["object"]] for r in rows]),
            "region": np.array([r["region"] for r in rows], dtype=object),
            "country": [r.get("ip_country", "") for r in rows], "classes": classes}
    cells = {}
    for r in rows:
        cells[r["region"]] = cells.get(r["region"], 0) + 1
    info = {"images_per_region": cells, "n_classes": len(classes),
            "dropped_classes": sorted(known - keep),
            "draft_labels": sum(r["status"] != "reviewed" for r in labels)}
    if dollarstreet:
        ds_rows, count = [], {}
        for r in sorted(read_ds_meta(root), key=lambda r: r["id"]):
            key = (r["geode_class"], r["level"])
            if r["geode_class"] in ds_exclude:
                continue                      # doubtful topic->class mapping: dropped from DS only
            if r["geode_class"] in index and count.get(key, 0) < ds_per_cell:
                count[key] = count.get(key, 0) + 1
                ds_rows.append(r)
        data["ds"] = {"files": [r["file"] for r in ds_rows],
                      "y": np.array([index[r["geode_class"]] for r in ds_rows], dtype=int),
                      "region": np.array([f"DS:{r['level']}" for r in ds_rows], dtype=object),
                      "country": [r["country"] for r in ds_rows],
                      "household": [r["household"] for r in ds_rows]}
        info["ds_images_per_level"] = {lvl: int(sum(1 for r in ds_rows if r["level"] == lvl))
                                       for lvl in LEVEL_NAMES}
        info["ds_excluded_classes"] = sorted(ds_exclude)
        info["ds_classes"] = sorted({r["geode_class"] for r in ds_rows})
        info["ds_countries"] = len({r["country"] for r in ds_rows})
        info["ds_households"] = len({(r["country"], r["household"]) for r in ds_rows})
    return data, labels, info


def dollarstreet_only(data, labels, img):
    """Keep the Dollar Street rows and only the classes they cover (candidate labels = DS classes).

    Used when the threshold is chosen on a Dollar Street income level, so source and targets share
    one dataset and one photo protocol."""
    ds = np.flatnonzero(np.char.startswith(np.asarray(data["region"]).astype(str), "DS:"))
    keep = sorted({int(c) for c in np.asarray(data["y"])[ds]})
    remap = {c: i for i, c in enumerate(keep)}
    out = {"y": np.array([remap[int(c)] for c in np.asarray(data["y"])[ds]]),
           "region": np.asarray(data["region"])[ds], "img": np.asarray(img)[ds],
           "country": np.asarray(data["country"], dtype=object)[ds],
           "household": np.asarray(data["household"], dtype=object)[ds],
           "classes": [data["classes"][c] for c in keep]}
    return out, [labels[c] for c in keep]


def run(root, model_key="siglip2-b16", conditions=("en/en", "vi/vi"), per_cell=40, seed=0,
        device="cuda", run_name=None, resamples=500, dollarstreet=False, ds_per_cell=60,
        ds_exclude=(), source="Europe"):
    from . import embed
    from .pilot import run_pilot

    root = Path(root)
    ds_source = str(source).startswith("DS:")
    data, labels, info = assemble(root, per_cell, seed, dollarstreet=dollarstreet or ds_source,
                                  ds_per_cell=ds_per_cell, ds_exclude=tuple(ds_exclude))
    print(json.dumps(info, ensure_ascii=False, indent=1))
    cache = root / "results" / "pilot" / "emb"
    # Encode the two sources separately so an existing GeoDE cache is reused as is.
    img = embed.cached_image_embeddings(model_key, data["files"], root / "geode", cache, device)
    if dollarstreet or ds_source:
        ds = data["ds"]
        ds_img = embed.cached_image_embeddings(model_key, ds["files"], root / "dollarstreet",
                                               cache, device)
        img = np.vstack([img, ds_img])
        n_geode = len(data["y"])
        data = {**data, "y": np.concatenate([data["y"], ds["y"]]),
                "region": np.concatenate([data["region"], ds["region"]]),
                # aligned with y/region; household only matters for the Dollar Street rows
                "country": np.array(list(data["country"]) + list(ds["country"]), dtype=object),
                "household": np.array([""] * n_geode + list(ds["household"]), dtype=object)}
    if ds_source:
        data, labels = dollarstreet_only(data, labels, img)
        img = data.pop("img")
    protos, scale = embed.text_prototypes(model_key, labels, conditions, device)
    out = root / "results" / "pilot" / (run_name or f"{model_key}_{time.strftime('%Y%m%d-%H%M')}")
    result = run_pilot({**data, "img": img}, protos, scale, out,
                       {"seed": seed, "resamples": resamples, "main_conds": list(conditions),
                        "source": source})
    (out / "inputs.json").write_text(json.dumps(
        {"model": model_key, "embed_model": embed.MODELS[model_key], "conditions": list(conditions),
         "per_cell": per_cell, "seed": seed, "logit_scale": scale, "info": info,
         "dollarstreet": dollarstreet, "ds_per_cell": ds_per_cell,
         "n_images": int(len(data["y"]))}, ensure_ascii=False, indent=2))
    print("Wrote", out)
    return result, out


# ---------------------------------------------------------------- Dollar Street (target axis: income)

# HF split of iamshnoo/dollarstreet (snake_case topic) -> GeoDE class. Conservative one-topic
# mappings from scripts/data_checks.py; three lighting topics fold into GeoDE `light_fixture`.
# Decision to review: "Trash/Waste" -> `dustbin` (GeoDE also has `waste_container`, a distractor).
DS_TOPIC_TO_CLASS = {
    "cooking_pots": "cooking_pot", "stove_hob": "stove", "toothbrush": "toothbrush",
    "front_door": "front_door", "soap_for_hands_and_body": "hand_soap", "spices": "spices",
    "tooth_paste": "toothpaste_toothpowder", "hair_brush_comb": "hairbrush_comb",
    "light_source_in_livingroom": "light_fixture", "light_source_in_kitchen": "light_fixture",
    "light_sources": "light_fixture", "plate_of_food": "plate_of_food",
    "switch_on_off": "light_switch", "trash_waste": "dustbin", "medication": "medicine",
    "toys": "toy", "cleaning_equipment": "cleaning_equipment", "backyard": "backyard",
    "bike": "bicycle", "car": "car", "worship_places": "religious_building", "boat": "boat",
}
# Gapminder income levels in international $ per month (daily x30): <2, 2-8, 8-32, >32 $/day.
LEVEL_EDGES = (60.0, 240.0, 960.0)
LEVEL_NAMES = ("L1", "L2", "L3", "L4")


def income_level(income):
    return LEVEL_NAMES[sum(float(income) >= e for e in LEVEL_EDGES)]


def read_ds_meta(root):
    meta_dir = Path(root) / "dollarstreet" / "meta"
    rows, seen = [], set()
    for done in sorted(meta_dir.glob("pilot_*._done")):
        csv_path = meta_dir / done.name.replace("._done", ".csv")
        if csv_path.exists():
            with open(csv_path, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    if r["id"] not in seen:
                        seen.add(r["id"])
                        rows.append(r)
    if not rows:
        raise FileNotFoundError(f"No finished Dollar Street shards under {meta_dir}.")
    return rows


def plan_ds_quota(cap, taken, shards_left):
    """Per-shard quota for one (class, level) cell: spread the remaining cap over the shards left."""
    return max(0, math.ceil((cap - taken) / max(1, shards_left)))


def fetch_dollarstreet_subset(root, per_cell=60, seed=0, repo="iamshnoo/dollarstreet", workers=16,
                              local_tmp="/content/tmp", topics=None):
    """Stream only the mapped topics of Dollar Street, <= per_cell originals per (class, income level).

    Metadata (income, country, household) is inline in the HF parquet, so no Kaggle token is needed.
    The selection is random within each shard and the cap is spread over the shards of a class, so a
    country-sorted shard cannot fill a cell with a single country. Original bytes, resumable via
    meta/pilot_<topic>._done, images/<id>.<ext> like the full download notebook.
    """
    import os
    from concurrent.futures import ThreadPoolExecutor

    import pyarrow.parquet as pq
    from huggingface_hub import HfApi, hf_hub_download

    ds = Path(root) / "dollarstreet"
    meta_dir = ds / "meta"
    meta_dir.mkdir(parents=True, exist_ok=True)
    api = HfApi()
    sha = api.dataset_info(repo).sha
    all_files = [f for f in api.list_repo_files(repo, repo_type="dataset", revision=sha)
                 if f.startswith("data/") and f.endswith(".parquet")]
    topics = sorted(topics or DS_TOPIC_TO_CLASS)
    shards = {t: sorted(f for f in all_files if f.split("/")[-1].startswith(t + "-0")) for t in topics}
    missing = [t for t, fs in shards.items() if not fs]
    if missing:
        raise ValueError(f"No parquet shards for topics {missing}; check the HF split names")
    taken, seen = {}, set()
    if list(meta_dir.glob("pilot_*._done")):
        for r in read_ds_meta(root):
            seen.add(r["id"])
            key = (r["geode_class"], r["level"])
            taken[key] = taken.get(key, 0) + 1
    left = {}
    for t in topics:
        left[DS_TOPIC_TO_CLASS[t]] = left.get(DS_TOPIC_TO_CLASS[t], 0) + len(shards[t])
    print(repo, sha, len(topics), "topics; per_cell =", per_cell, flush=True)

    def ext_of(b, path=None):
        if b[:3] == b"\xff\xd8\xff":
            return "jpg"
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return "png"
        if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            return "webp"
        return path.rsplit(".", 1)[-1].lower() if path and "." in path else "bin"

    def write(item):
        path, data = item
        if path.exists() and path.stat().st_size == len(data):
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        tmp.write_bytes(data)
        tmp.rename(path)

    for t in topics:
        cls = DS_TOPIC_TO_CLASS[t]
        for si, fn in enumerate(shards[t]):
            marker = meta_dir / f"pilot_{t}_{si:02d}._done"
            if marker.exists():
                left[cls] -= 1
                continue
            local = hf_hub_download(repo, fn, repo_type="dataset", revision=sha, local_dir=local_tmp)
            pf = pq.ParquetFile(local)
            rng = np.random.default_rng([seed, zlib.crc32(t.encode()), si])
            cand = {}
            for rg in range(pf.num_row_groups):
                head = pf.read_row_group(rg, columns=["id", "type", "income", "country_name",
                                                      "place", "topics"]).to_pylist()
                for ri, h in enumerate(head):
                    if h["type"] != "image" or h["id"] in seen or not h["income"]:
                        continue
                    cand.setdefault((cls, income_level(h["income"])), []).append((rg, ri, h))
            chosen = {}
            for key in sorted(cand):
                quota = plan_ds_quota(per_cell, taken.get(key, 0), left[cls])
                pick = rng.choice(len(cand[key]), min(quota, len(cand[key])), replace=False)
                for j in pick:
                    rg, ri, h = cand[key][j]
                    chosen.setdefault(rg, []).append((ri, h, key))
                taken[key] = taken.get(key, 0) + len(pick)
            rows, items = [], []
            for rg, picks in sorted(chosen.items()):
                images = pf.read_row_group(rg, columns=["image"]).column("image").to_pylist()
                for ri, h, key in picks:
                    if h["id"] in seen:
                        continue
                    seen.add(h["id"])
                    b, src = images[ri]["bytes"], images[ri].get("path")
                    rel = f"images/{h['id']}.{ext_of(b, src)}"
                    items.append((ds / rel, b))
                    rows.append({"file": rel, "id": h["id"], "topic_split": t, "geode_class": key[0],
                                 "level": key[1], "income": h["income"], "country": h["country_name"],
                                 "household": h["place"], "topics": h["topics"], "bytes": len(b)})
            with ThreadPoolExecutor(workers) as ex:
                list(ex.map(write, items))
            if rows:
                with open(meta_dir / f"pilot_{t}_{si:02d}.csv", "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=list(rows[0]))
                    w.writeheader()
                    w.writerows(rows)
            marker.touch()
            os.remove(local)
            left[cls] -= 1
            print(f"{t} shard {si + 1}/{len(shards[t])}: kept {len(rows)} images", flush=True)
    note = {"repo": repo, "revision": sha, "per_cell": per_cell, "seed": seed,
            "level_edges_usd_per_month": LEVEL_EDGES,
            "note": "pilot subset of mapped topics; original bytes; cells capped"}
    (ds / "pilot_subset.json").write_text(json.dumps(note, indent=2))
    return taken
