"""Kaggle GPU inference for the concept-frequency proxy analysis (design: config_proxy.json).

Runs the two E1 checkpoints (OpenAI CLIP ViT-L/14, SigLIP 2 B/16; same revisions as E1) on one
dataset per notebook, with the class names, prompts and image IDs of the matching pilot arm, so the
per-class A/B split is identical to the OpenCLIP LAION-400M run. CF_DATASET selects the dataset:
  imagenet    Kaggle competition data imagenet-object-localization-challenge (ILSVRC2012 val)
  let-it-wag  bethgelab/Let-It-Wag @ e052bb4 from Hugging Face
Writes predictions_<model>.csv, run_<model>.json and embeddings_<model>.npz to /kaggle/working.
CF_MODELS (comma-separated names) limits the run to some entries of MODELS. A model entry with
"canonicalize": true applies the official SigLIP text canonicalization of big_vision (also used by
open_clip for SigLIP): "_" -> space, punctuation removed, lower case (README: deviation, 02/12).
Outside Kaggle (scripts/run_all.sh): CF_IMAGENET_DIR names the local ILSVRC/imagenet-1k copy that
`vlm-probe fetch imagenet-val` writes, LIW_LOCAL_SHARDS the Let It Wag! shards, CF_OUT the output
folder and CF_NO_PIP=1 keeps the project environment.
"""
import csv
import hashlib
import json
import os
import string
import subprocess
import sys
import time
import urllib.request
from io import BytesIO
from pathlib import Path

DATASET = os.environ.get("CF_DATASET", "imagenet")
MODELS = json.loads(r"""[{"name": "clip_l14", "hf_id": "openai/clip-vit-large-patch14", "revision": "32bd64288804d66eefd0ccbe215aa642df71cc41"}, {"name": "siglip2_b16", "hf_id": "google/siglip2-base-patch16-224", "revision": "75de2d55ec2d0b4efc50b3e9ad70dba96a7b2fa2"}, {"name": "siglip2_b16_canon", "hf_id": "google/siglip2-base-patch16-224", "revision": "75de2d55ec2d0b4efc50b3e9ad70dba96a7b2fa2", "canonicalize": true}]""")
if os.environ.get("CF_MODELS"):
    MODELS = [m for m in MODELS if m["name"] in os.environ["CF_MODELS"].split(",")]
IMAGENET_CLASS_SHA256 = "cc7a979c9a16de6f661e2d763d8afb65db32b616ff0e04d3a33ae12eed2e5d75"
COUNTS_URL = ("https://raw.githubusercontent.com/bethgelab/frequency_determines_performance/"
              "11ef009f9d0d9c0d190b4ede58e07d378ef79d32/search_counts/"
              "imagenet_laion400m_integrated_tlemmatized_i0.7_search_counts.json")
LIW = dict(hf_source="bethgelab/Let-It-Wag", hf_revision="e052bb4994db06c9dd44d6e2e17ed5cb2a6001fe",
           label_names_sha256="5cf5d3702435b89fb75c5cce1e73bf6491e5a97325c65cccb454b5ad293578d1")
LIW_TEMPLATES = json.loads(r"""["a bad photo of a {c}.", "a photo of many {c}.", "a sculpture of a {c}.", "a photo of the hard to see {c}.", "a low resolution photo of the {c}.", "a rendering of a {c}.", "graffiti of a {c}.", "a bad photo of the {c}.", "a cropped photo of the {c}.", "a tattoo of a {c}.", "the embroidered {c}.", "a photo of a hard to see {c}.", "a bright photo of a {c}.", "a photo of a clean {c}.", "a photo of a dirty {c}.", "a dark photo of the {c}.", "a drawing of a {c}.", "a photo of my {c}.", "the plastic {c}.", "a photo of the cool {c}.", "a close-up photo of a {c}.", "a black and white photo of the {c}.", "a painting of the {c}.", "a painting of a {c}.", "a pixelated photo of the {c}.", "a sculpture of the {c}.", "a bright photo of the {c}.", "a cropped photo of a {c}.", "a plastic {c}.", "a photo of the dirty {c}.", "a jpeg corrupted photo of a {c}.", "a blurry photo of the {c}.", "a photo of the {c}.", "a good photo of the {c}.", "a rendering of the {c}.", "a {c} in a video game.", "a photo of one {c}.", "a doodle of a {c}.", "a close-up photo of the {c}.", "a photo of a {c}.", "the origami {c}.", "the {c} in a video game.", "a sketch of a {c}.", "a doodle of the {c}.", "a origami {c}.", "a low resolution photo of a {c}.", "the toy {c}.", "a rendition of the {c}.", "a photo of the clean {c}.", "a photo of a large {c}.", "a rendition of a {c}.", "a photo of a nice {c}.", "a photo of a weird {c}.", "a blurry photo of a {c}.", "a cartoon {c}.", "art of a {c}.", "a sketch of the {c}.", "a embroidered {c}.", "a pixelated photo of a {c}.", "itap of the {c}.", "a jpeg corrupted photo of the {c}.", "a good photo of a {c}.", "a plushie {c}.", "a photo of the nice {c}.", "a photo of the small {c}.", "a photo of the weird {c}.", "the cartoon {c}.", "art of the {c}.", "a drawing of the {c}.", "a photo of the large {c}.", "a black and white photo of a {c}.", "the plushie {c}.", "a dark photo of a {c}.", "itap of a {c}.", "graffiti of the {c}.", "a toy {c}.", "itap of my {c}.", "a photo of a cool {c}.", "a photo of a small {c}.", "a tattoo of the {c}."]""")
SUFFIXES = ("bird", "flowers", "aircraft", "food")
OUT = Path(os.environ.get("CF_OUT") or ("/kaggle/working" if Path("/kaggle/working").exists() else "proxy_out"))


def canonicalize(text):
    """big_vision prompt_engineering.canonicalize_text (as open_clip.tokenizer.canonicalize_text)."""
    text = text.replace("_", " ").translate(str.maketrans("", "", string.punctuation)).lower()
    return " ".join(text.split()).strip()


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def imagenet():
    """(classnames, templates, [(image_id, label, path or bytes)]) for the 50,000 val images, from the
    Kaggle competition data, or from the ILSVRC/imagenet-1k parquet shards in CF_IMAGENET_DIR."""
    from open_clip.zero_shot_metadata import OPENAI_IMAGENET_TEMPLATES
    names = list(json.load(urllib.request.urlopen(COUNTS_URL)))
    templates = [t("{c}") for t in OPENAI_IMAGENET_TEMPLATES]
    if os.environ.get("CF_IMAGENET_DIR"):
        import re
        import pyarrow.parquet as pq
        root = Path(os.environ["CF_IMAGENET_DIR"])
        wnids = re.findall(r'"(n\d{8})":', (root / "classes.py").read_text())
    else:
        inp = Path(os.environ.get("CF_INPUT", "/kaggle/input"))
        comp = sorted([*inp.glob("*/LOC_val_solution.csv"), *inp.glob("*/*/LOC_val_solution.csv")])[0].parent
        wnids = [line.split()[0] for line in open(comp / "LOC_synset_mapping.txt") if line.strip()]
    joined = "\n".join(f"{w}\t{n}" for w, n in zip(wnids, names))
    assert hashlib.sha256(joined.encode()).hexdigest() == IMAGENET_CLASS_SHA256, "class list mismatch"
    if os.environ.get("CF_IMAGENET_DIR"):
        items = []
        for shard in sorted((root / "data").glob("validation-*.parquet")):
            t = pq.read_table(shard)
            for img, y in zip(t.column("image").to_pylist(), t.column("label").to_pylist()):
                stem = Path(img["path"]).stem
                assert stem.endswith(wnids[y]), (stem, wnids[y])
                items.append((stem.rsplit("_", 1)[0], y, img["bytes"]))
        return names, templates, [sorted(items, key=lambda x: x[0])]
    index = {w: i for i, w in enumerate(wnids)}
    val = comp / "ILSVRC" / "Data" / "CLS-LOC" / "val"
    with open(comp / "LOC_val_solution.csv") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: r["ImageId"])
    items = [(r["ImageId"], index[r["PredictionString"].split()[0]], str(val / f"{r['ImageId']}.JPEG"))
             for r in rows]
    return names, templates, [items]


def let_it_wag():
    """(classnames, templates, [items per shard]); IDs as in the Let It Wag! pilot arm."""
    import pyarrow.parquet as pq
    from huggingface_hub import snapshot_download
    local = os.environ.get("LIW_LOCAL_SHARDS")
    if local:
        shards = sorted(Path(local).glob("train-*.parquet"))
    else:
        root = Path(snapshot_download(LIW["hf_source"], repo_type="dataset", revision=LIW["hf_revision"],
                                      allow_patterns=["data/*.parquet"], local_dir="/tmp/liw"))
        shards = sorted((root / "data").glob("train-*.parquet"))
    meta = pq.ParquetFile(shards[0]).schema_arrow.metadata
    folders = json.loads(meta[b"huggingface"])["info"]["features"]["label"]["names"]
    assert hashlib.sha256("\n".join(folders).encode()).hexdigest() == LIW["label_names_sha256"]
    names = ["_".join(f.split("_")[:-1]) if f.split("_")[-1] in SUFFIXES else f for f in folders]
    limit = int(os.environ.get("CF_LIMIT", "0"))

    def shard_items(s, path):
        t = pq.read_table(path, columns=["image", "label"])
        blobs = [x["bytes"] for x in t.column("image").to_pylist()]
        ys = t.column("label").to_pylist()
        if limit:
            blobs, ys = blobs[:limit], ys[:limit]
        return [(f"{s:02d}-{i:06d}-{hashlib.sha1(b).hexdigest()[:12]}", y, b)
                for i, (b, y) in enumerate(zip(blobs, ys))]

    return names, LIW_TEMPLATES, [lambda s=s, p=p: shard_items(s, p) for s, p in enumerate(shards)]


def main():
    if not os.environ.get("CF_NO_PIP"):  # local smoke test uses the project environment
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==4.57.1",
                        "open_clip_torch==3.2.0"], check=True)
    import numpy as np
    import torch
    import transformers
    from PIL import Image
    from torch.utils.data import DataLoader, Dataset
    from transformers import AutoModel, AutoProcessor

    OUT.mkdir(parents=True, exist_ok=True)
    names, templates, parts = imagenet() if DATASET == "imagenet" else let_it_wag()
    log("dataset", DATASET, "classes", len(names), "templates", len(templates))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    workers = 0 if os.environ.get("LIW_LOCAL_SHARDS") else (os.cpu_count() or 2)

    for m in MODELS:
        model = AutoModel.from_pretrained(m["hf_id"], revision=m["revision"]).to(device).eval()
        proc = AutoProcessor.from_pretrained(m["hf_id"], revision=m["revision"], use_fast=False)
        tok, img_proc = proc.tokenizer, proc.image_processor
        max_len = model.config.text_config.max_position_embeddings
        truncated = 0
        with torch.no_grad():
            protos = []
            for name in names:
                texts = [t.replace("{c}", name) for t in templates]
                if m.get("canonicalize"):
                    texts = [canonicalize(t) for t in texts]
                truncated += sum(len(ids) > max_len for ids in tok(texts)["input_ids"])
                enc = tok(texts, padding="max_length", max_length=max_len, truncation=True,
                          return_tensors="pt").to(device)
                e = model.get_text_features(**enc).float()
                e = e / e.norm(dim=-1, keepdim=True)
                p = e.mean(0)
                protos.append(p / p.norm())
            text = torch.stack(protos)
            scale = float(model.logit_scale.exp())

        class DS(Dataset):
            def __init__(self, items):
                self.items = items

            def __len__(self):
                return len(self.items)

            def __getitem__(self, i):
                x = self.items[i][2]
                with (Image.open(x) if isinstance(x, str) else Image.open(BytesIO(x))) as im:
                    return img_proc(im.convert("RGB"), return_tensors="pt")["pixel_values"][0]

        ids, labels, feats = [], [], []
        for part in parts:
            items = part() if callable(part) else part
            if DATASET == "imagenet" and os.environ.get("CF_LIMIT"):
                items = items[:int(os.environ["CF_LIMIT"])]
            loader = DataLoader(DS(items), batch_size=128, num_workers=workers, shuffle=False)
            with torch.no_grad(), torch.autocast(device, dtype=torch.float16, enabled=device == "cuda"):
                for x in loader:
                    e = model.get_image_features(pixel_values=x.to(device)).float()
                    feats.append((e / e.norm(dim=-1, keepdim=True)).cpu().numpy())
            ids += [i for i, _, _ in items]
            labels += [y for _, y, _ in items]
            log(m["name"], "images", len(ids))
        image = np.concatenate(feats)
        labels = np.array(labels)
        cos = image @ text.cpu().numpy().T
        z = scale * cos
        z -= z.max(1, keepdims=True)
        prob = np.exp(z)
        prob /= prob.sum(1, keepdims=True)
        top2 = np.argsort(-cos, axis=1)[:, :2]
        pred, msp = top2[:, 0], prob.max(1)
        r = np.arange(len(cos))
        margin = cos[r, top2[:, 0]] - cos[r, top2[:, 1]]
        np.savez_compressed(OUT / f"embeddings_{m['name']}.npz", image=image.astype(np.float16),
                            text=text.cpu().numpy(), ids=np.array(ids), labels=labels)
        with open(OUT / f"predictions_{m['name']}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["dataset", "image_id", "true_class", "true_name", "predicted_class", "correct",
                        "confidence", "msp", "margin"])
            for i, y, p, sc, g in zip(ids, labels, pred, msp, margin):
                w.writerow([DATASET, i, int(y), names[y], int(p), int(p == y), f"{sc:.8f}", f"{sc:.8f}",
                            f"{g:.8f}"])
        run = dict(dataset=DATASET, model=m, device=device, logit_scale=scale, images=len(ids),
                   classes=len(names), accuracy=float((pred == labels).mean()),
                   truncated_prompts=int(truncated), max_text_len=int(max_len),
                   torch=torch.__version__, transformers=transformers.__version__,
                   python=sys.version.split()[0])
        (OUT / f"run_{m['name']}.json").write_text(json.dumps(run, indent=2) + "\n")
        log("done", json.dumps(run))
        del model
        if device == "cuda":
            torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
