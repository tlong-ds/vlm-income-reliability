"""Concept-frequency pilot on ImageNet-1k val with OpenCLIP ViT-B/32 laion400m_e32.

    mapping  WNID <-> class name <-> LAION-400M counts <-> published accuracy
    infer    per-image predictions and scores (streams parquet shards from Drive)
    analyze  support tables, AUROC_f by count group, out-of-sample check of log1p(count)

Design is fixed in config.json (frozen before inference). Run with
`uv run --locked --group concept python experiments/concept_frequency/cf_pilot.py <cmd> ...`.
"""
import argparse
import csv
import hashlib
import json
import re
import shutil
import threading
import queue
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- mapping
def mapping(vlm_data, out):
    out.mkdir(parents=True, exist_ok=True)
    cf = vlm_data / "concept-frequency"
    c = CONFIG["counts"]
    primary = json.loads((cf / c["primary"]).read_text())
    rampp = json.loads((cf / c["sensitivity"]).read_text())
    pub = json.loads((cf / c["published_accuracy"]).read_text())[c["published_key"]]
    src = (vlm_data / "imagenet-val" / "classes.py").read_text()
    wnids = re.findall(r'"(n\d{8})": "([^"]*)"', src)
    names = list(primary)
    assert len(wnids) == 1000 and [w for w, _ in wnids] == sorted(w for w, _ in wnids)
    assert len(set(names)) == 1000 and list(pub["classwise"]) == names, "class-name order differs"

    from open_clip.zero_shot_metadata import IMAGENET_CLASSNAMES
    renamed = [(i, IMAGENET_CLASSNAMES[i], names[i]) for i in range(1000)
               if IMAGENET_CLASSNAMES[i] != names[i]]
    rows = []
    for i, ((wnid, wn_name), name) in enumerate(zip(wnids, names)):
        rows.append(dict(index=i, wnid=wnid, wordnet_name=wn_name, classname=name,
                         count_integrated=primary[name], count_rampp=rampp.get(name, ""),
                         published_acc=pub["classwise"][name]))
    write_csv(out / "mapping.csv", rows, list(rows[0]))
    report = dict(
        classes=1000, matched_primary=sum(r["classname"] in primary for r in rows),
        matched_rampp=sum(r["classname"] in rampp for r in rows),
        matched_published=sum(r["classname"] in pub["classwise"] for r in rows),
        zero_counts_primary=sum(r["count_integrated"] == 0 for r in rows),
        zero_counts_rampp=sum(r["count_rampp"] == 0 for r in rows),
        renamed_vs_open_clip=[dict(index=i, open_clip=a, authors=b) for i, a, b in renamed],
        published_full_acc=pub["full"],
        sha256={k: sha256(cf / c[k]) for k in ("primary", "sensitivity", "published_accuracy")},
        counts_revision=c["revision"])
    (out / "mapping_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "sha256"}, indent=1))


# ---------------------------------------------------------------- inference
def shard_paths(data_dir):
    return sorted(Path(data_dir).glob("validation-*-of-*.parquet"))


def prefetch(shards, local_dir, depth=2):
    """Copy shards to local disk in a background thread (Drive streaming reads are unreliable)."""
    q = queue.Queue(maxsize=depth)

    def work():
        for s in shards:
            dst = local_dir / s.name
            if not dst.exists():
                shutil.copyfile(s, str(dst) + ".part")
                Path(str(dst) + ".part").rename(dst)
            q.put(dst)
        q.put(None)

    threading.Thread(target=work, daemon=True).start()
    while (item := q.get()) is not None:
        yield item


def infer(vlm_data, out, limit=None, batch=256, keep_shards=False):
    import pyarrow.parquet as pq
    import torch
    import open_clip
    from PIL import Image
    from open_clip.zero_shot_metadata import OPENAI_IMAGENET_TEMPLATES

    out.mkdir(parents=True, exist_ok=True)
    m = CONFIG["model"]
    device = ("cuda" if torch.cuda.is_available()
              else "mps" if torch.backends.mps.is_available() else "cpu")
    model, _, preprocess = open_clip.create_model_and_transforms(m["architecture"],
                                                                 pretrained=m["pretrained"])
    model = model.to(device).eval()
    tokenizer = open_clip.get_tokenizer(m["architecture"])
    names = [r["classname"] for r in csv.DictReader(open(out / "mapping.csv"))]
    wnids = [r["wnid"] for r in csv.DictReader(open(out / "mapping.csv"))]

    with torch.no_grad():
        protos = []
        for name in names:
            t = model.encode_text(tokenizer([tpl(name) for tpl in OPENAI_IMAGENET_TEMPLATES]).to(device))
            t = t / t.norm(dim=-1, keepdim=True)
            p = t.mean(0)
            protos.append(p / p.norm())
        text = torch.stack(protos)                       # C x D
        scale = float(model.logit_scale.exp())
    np.save(out / "text_protos.npy", text.cpu().numpy())

    def load(b):
        with Image.open(BytesIO(b)) as im:
            return preprocess(im.convert("RGB"))

    import os
    pool = ThreadPoolExecutor(max(4, 2 * (os.cpu_count() or 2)))
    ids, labels, feats = [], [], []
    local = out / "_shards"
    local.mkdir(exist_ok=True)
    shards = shard_paths(vlm_data / "imagenet-val" / "data")
    done = 0
    for path in prefetch(shards, local):
        f = pq.ParquetFile(path)
        for rb in f.iter_batches(batch_size=batch, columns=["image", "label"]):
            imgs = rb.column("image").to_pylist()
            lab = rb.column("label").to_pylist()
            if limit is not None:
                keep = max(0, min(len(imgs), limit - done))
                imgs, lab = imgs[:keep], lab[:keep]
            if not imgs:
                break
            x = torch.stack(list(pool.map(load, [i["bytes"] for i in imgs]))).to(device)
            with torch.no_grad():
                e = model.encode_image(x)
                e = e / e.norm(dim=-1, keepdim=True)
            feats.append(e.cpu().numpy().astype(np.float32))
            for i, y in zip(imgs, lab):
                stem = Path(i["path"]).stem              # ILSVRC2012_val_00027555_n01824575
                assert stem.endswith(wnids[y]), (stem, wnids[y])
                ids.append(stem.rsplit("_", 1)[0])
                labels.append(y)
            done += len(imgs)
        if not keep_shards:
            path.unlink()
        print(f"{path.name}: {done} images", flush=True)
        if limit is not None and done >= limit:
            break

    image = np.concatenate(feats)
    labels = np.array(labels)
    cos = image @ text.cpu().numpy().T                   # N x C
    logits = scale * cos
    z = logits - logits.max(1, keepdims=True)
    prob = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    top2 = np.argsort(-cos, axis=1)[:, :2]
    pred = top2[:, 0]
    msp = prob.max(1)
    margin = cos[np.arange(len(cos)), top2[:, 0]] - cos[np.arange(len(cos)), top2[:, 1]]
    np.savez_compressed(out / "embeddings.npz", image=image.astype(np.float16), ids=np.array(ids),
                        labels=labels)
    rows = [dict(dataset="imagenet-1k-val", image_id=i, true_class=int(y), true_wnid=wnids[y],
                 predicted_class=int(p), correct=int(p == y), confidence=f"{s:.8f}",
                 msp=f"{s:.8f}", margin=f"{g:.8f}")
            for i, y, p, s, g in zip(ids, labels, pred, msp, margin)]
    write_csv(out / "predictions.csv", rows, list(rows[0]))
    run = dict(config=CONFIG, device=device, logit_scale=scale, images=len(ids),
               accuracy=float((pred == labels).mean()), torch=torch.__version__,
               open_clip=open_clip.__version__, limit=limit,
               shards=[p.name for p in shards])
    (out / "run.json").write_text(json.dumps(run, indent=2) + "\n")
    print(f"accuracy {run['accuracy']:.4f} on {len(ids)} images (scale {scale:.2f})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("mapping", "infer", "analyze"):
        p = sub.add_parser(name)
        p.add_argument("--vlm-data", type=Path, required=name != "analyze")
        p.add_argument("--out", type=Path, required=True)
        if name == "infer":
            p.add_argument("--limit", type=int)
            p.add_argument("--keep-shards", action="store_true")
        if name == "analyze":
            p.add_argument("--report", type=Path)
    a = ap.parse_args()
    if a.cmd == "mapping":
        mapping(a.vlm_data, a.out)
    elif a.cmd == "infer":
        infer(a.vlm_data, a.out, a.limit, keep_shards=a.keep_shards)
    else:
        from cf_analyze import analyze
        analyze(a.out, a.report)


if __name__ == "__main__":
    main()
