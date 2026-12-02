"""Kaggle GPU inference for the Let It Wag! concept-frequency pilot (design: config_liw.json).

Downloads bethgelab/Let-It-Wag at the pinned revision from Hugging Face (public, no token), checks
the label list against the frozen SHA-256, encodes all images with OpenCLIP ViT-B-32 laion400m_e32
and the authors' let_it_wag_combined prompts, and writes predictions.csv, embeddings.npz,
text_protos.npy and run.json to /kaggle/working. The CONFIG block below is copied verbatim from
config_liw.json (keys name, dataset, model, prompts, scores).
Outside Kaggle (scripts/run_all.sh): LIW_LOCAL_SHARDS names the shards that
`vlm-probe fetch let-it-wag` writes and CF_OUT the output folder.
"""
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path

CONFIG = json.loads(r'''{
 "name": "concept-frequency-pilot-liw-v1",
 "dataset": {
  "name": "let-it-wag",
  "hf_source": "bethgelab/Let-It-Wag",
  "hf_revision": "e052bb4994db06c9dd44d6e2e17ed5cb2a6001fe",
  "drive_folder": "vlm-data/let-it-wag/data",
  "classes": 290,
  "per_class": 450,
  "label_names_sha256": "5cf5d3702435b89fb75c5cce1e73bf6491e5a97325c65cccb454b5ad293578d1",
  "label_rule": "HF label index = sorted class-folder names; class name = folder name with a trailing _bird/_flowers/_aircraft/_food removed (authors' downstream_dataloader.let_it_wag_combined @ 11ef009); underscores kept"
 },
 "model": {
  "library": "open_clip_torch==3.2.0",
  "architecture": "ViT-B-32",
  "pretrained": "laion400m_e32",
  "precision": "float32",
  "device": "cuda (Kaggle)"
 },
 "prompts": {
  "templates": [
   "a bad photo of a {c}.",
   "a photo of many {c}.",
   "a sculpture of a {c}.",
   "a photo of the hard to see {c}.",
   "a low resolution photo of the {c}.",
   "a rendering of a {c}.",
   "graffiti of a {c}.",
   "a bad photo of the {c}.",
   "a cropped photo of the {c}.",
   "a tattoo of a {c}.",
   "the embroidered {c}.",
   "a photo of a hard to see {c}.",
   "a bright photo of a {c}.",
   "a photo of a clean {c}.",
   "a photo of a dirty {c}.",
   "a dark photo of the {c}.",
   "a drawing of a {c}.",
   "a photo of my {c}.",
   "the plastic {c}.",
   "a photo of the cool {c}.",
   "a close-up photo of a {c}.",
   "a black and white photo of the {c}.",
   "a painting of the {c}.",
   "a painting of a {c}.",
   "a pixelated photo of the {c}.",
   "a sculpture of the {c}.",
   "a bright photo of the {c}.",
   "a cropped photo of a {c}.",
   "a plastic {c}.",
   "a photo of the dirty {c}.",
   "a jpeg corrupted photo of a {c}.",
   "a blurry photo of the {c}.",
   "a photo of the {c}.",
   "a good photo of the {c}.",
   "a rendering of the {c}.",
   "a {c} in a video game.",
   "a photo of one {c}.",
   "a doodle of a {c}.",
   "a close-up photo of the {c}.",
   "a photo of a {c}.",
   "the origami {c}.",
   "the {c} in a video game.",
   "a sketch of a {c}.",
   "a doodle of the {c}.",
   "a origami {c}.",
   "a low resolution photo of a {c}.",
   "the toy {c}.",
   "a rendition of the {c}.",
   "a photo of the clean {c}.",
   "a photo of a large {c}.",
   "a rendition of a {c}.",
   "a photo of a nice {c}.",
   "a photo of a weird {c}.",
   "a blurry photo of a {c}.",
   "a cartoon {c}.",
   "art of a {c}.",
   "a sketch of the {c}.",
   "a embroidered {c}.",
   "a pixelated photo of a {c}.",
   "itap of the {c}.",
   "a jpeg corrupted photo of the {c}.",
   "a good photo of a {c}.",
   "a plushie {c}.",
   "a photo of the nice {c}.",
   "a photo of the small {c}.",
   "a photo of the weird {c}.",
   "the cartoon {c}.",
   "art of the {c}.",
   "a drawing of the {c}.",
   "a photo of the large {c}.",
   "a black and white photo of a {c}.",
   "the plushie {c}.",
   "a dark photo of a {c}.",
   "itap of a {c}.",
   "graffiti of the {c}.",
   "a toy {c}.",
   "itap of my {c}.",
   "a photo of a cool {c}.",
   "a photo of a small {c}.",
   "a tattoo of the {c}."
  ],
  "templates_source": "src/zero_shot_templates.py ensemble_templates['let_it_wag_combined'] @ 11ef009",
  "ensemble": "L2-normalise each template embedding, mean over templates, L2-normalise"
 },
 "scores": {
  "primary": "msp: max softmax(model.logit_scale.exp() * cosine)",
  "secondary": "margin: top-1 minus top-2 ensemble cosine"
 }
}''')
OUT = Path(os.environ.get("CF_OUT") or ("/kaggle/working" if Path("/kaggle/working").exists() else "liw_out"))
SUFFIXES = ("bird", "flowers", "aircraft", "food")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def class_name(folder):
    parts = folder.split("_")
    return "_".join(parts[:-1]) if parts[-1] in SUFFIXES else folder


def main():
    try:
        import open_clip  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "open_clip_torch==3.2.0"], check=True)
    import numpy as np
    import pyarrow.parquet as pq
    import torch
    import open_clip
    from huggingface_hub import snapshot_download
    from PIL import Image
    from torch.utils.data import DataLoader, Dataset

    OUT.mkdir(parents=True, exist_ok=True)
    ds = CONFIG["dataset"]
    local = os.environ.get("LIW_LOCAL_SHARDS")  # smoke test: folder with already downloaded shards
    if local:
        shards = sorted(Path(local).glob("train-*.parquet"))
    else:
        root = Path(snapshot_download(ds["hf_source"], repo_type="dataset", revision=ds["hf_revision"],
                                      allow_patterns=["data/*.parquet", "README.md"], local_dir="/tmp/liw"))
        shards = sorted((root / "data").glob("train-*.parquet"))
    limit = int(os.environ.get("LIW_LIMIT", "0"))  # smoke test: images per shard
    log("shards", len(shards))
    meta = pq.ParquetFile(shards[0]).schema_arrow.metadata or {}
    features = json.loads(meta[b"huggingface"])["info"]["features"]
    folders = features["label"]["names"]
    sha = hashlib.sha256("\n".join(folders).encode()).hexdigest()
    assert sha == ds["label_names_sha256"], ("label list mismatch", sha)
    names = [class_name(f) for f in folders]
    assert len(names) == ds["classes"] == len(set(names))

    device = "cuda" if torch.cuda.is_available() else "cpu"
    log("device", device, torch.cuda.get_device_name(0) if device == "cuda" else "")
    m = CONFIG["model"]
    model, _, preprocess = open_clip.create_model_and_transforms(m["architecture"], pretrained=m["pretrained"])
    model = model.to(device).eval()
    tok = open_clip.get_tokenizer(m["architecture"])
    templates = CONFIG["prompts"]["templates"]
    with torch.no_grad():
        protos = []
        for name in names:
            t = model.encode_text(tok([tpl.replace("{c}", name) for tpl in templates]).to(device))
            t = t / t.norm(dim=-1, keepdim=True)
            p = t.mean(0)
            protos.append(p / p.norm())
        text = torch.stack(protos)
        scale = float(model.logit_scale.exp())
    np.save(OUT / "text_protos.npy", text.cpu().numpy())

    class DS(Dataset):
        def __init__(self, blobs):
            self.blobs = blobs

        def __len__(self):
            return len(self.blobs)

        def __getitem__(self, i):
            with Image.open(BytesIO(self.blobs[i])) as im:
                return preprocess(im.convert("RGB"))

    ids, labels, feats = [], [], []
    for s, shard in enumerate(shards):
        t = pq.read_table(shard, columns=["image", "label"])
        imgs, ys = t.column("image").to_pylist(), t.column("label").to_pylist()
        blobs = [x["bytes"] for x in imgs]
        if limit:
            blobs, ys = blobs[:limit], ys[:limit]
        ids += [f"{s:02d}-{i:06d}-{hashlib.sha1(b).hexdigest()[:12]}" for i, b in enumerate(blobs)]
        labels += ys
        loader = DataLoader(DS(blobs), batch_size=256, num_workers=0 if local else (os.cpu_count() or 2),
                            shuffle=False)
        with torch.no_grad():
            for x in loader:
                e = model.encode_image(x.to(device))
                feats.append((e / e.norm(dim=-1, keepdim=True)).float().cpu().numpy())
        log("shard", s, "images", len(blobs), "total", len(ids))
        del t, imgs, blobs
    image = np.concatenate(feats)
    labels = np.array(labels)
    counts = np.bincount(labels, minlength=len(names))
    log("images", len(ids), "per class min/max", counts.min(), counts.max())
    cos = image @ text.cpu().numpy().T
    z = scale * cos
    z -= z.max(1, keepdims=True)
    prob = np.exp(z)
    prob /= prob.sum(1, keepdims=True)
    top2 = np.argsort(-cos, axis=1)[:, :2]
    pred, msp = top2[:, 0], prob.max(1)
    r = np.arange(len(cos))
    margin = cos[r, top2[:, 0]] - cos[r, top2[:, 1]]
    np.savez_compressed(OUT / "embeddings.npz", image=image.astype(np.float16), ids=np.array(ids), labels=labels)
    with open(OUT / "predictions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "image_id", "true_class", "true_name", "predicted_class", "correct",
                    "confidence", "msp", "margin"])
        for i, y, p, sc, g in zip(ids, labels, pred, msp, margin):
            w.writerow(["let-it-wag", i, int(y), names[y], int(p), int(p == y), f"{sc:.8f}", f"{sc:.8f}", f"{g:.8f}"])
    run = dict(source=f"hf:{ds['hf_source']}@{ds['hf_revision']}", device=device,
               gpu=torch.cuda.get_device_name(0) if device == "cuda" else None, logit_scale=scale,
               images=len(ids), classes=len(names), per_class_min=int(counts.min()), per_class_max=int(counts.max()),
               accuracy=float((pred == labels).mean()), torch=torch.__version__, open_clip=open_clip.__version__,
               python=sys.version.split()[0], model=f"{m['architecture']}/{m['pretrained']}", templates=len(templates),
               label_names_sha256=sha)
    (OUT / "run.json").write_text(json.dumps(run, indent=2) + "\n")
    log("done", json.dumps(run))


if __name__ == "__main__":
    main()
