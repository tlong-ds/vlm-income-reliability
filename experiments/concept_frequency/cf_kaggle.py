"""Kaggle GPU inference for the concept-frequency pilot (design: config.json).

Class list: WNIDs in label order (competition LOC_synset_mapping.txt or HF classes.py) joined with
the authors' class names (key order of their ImageNet count JSON at the pinned commit); the joined
list must match CLASS_SHA256, computed from the local mapping.csv.
Data source, in order:
  1. Kaggle competition data `imagenet-object-localization-challenge` (original ILSVRC2012 val JPEGs)
  2. Hugging Face `ILSVRC/imagenet-1k` @ 49e2ee2 parquet (same files as Drive vlm-data/imagenet-val),
     needs a Kaggle secret HF_TOKEN attached to the notebook.
Writes predictions.csv, embeddings.npz, text_protos.npy and run.json to /kaggle/working.

Outside Kaggle (scripts/run_all.sh): CF_IMAGENET_DIR names a local copy of source 2 (the folder
holding data/validation-*.parquet and classes.py, as `vlm-probe fetch imagenet-val` writes it),
CF_INPUT replaces /kaggle/input, CF_OUT replaces /kaggle/working and HF_TOKEN the Kaggle secret.
"""
import csv
import json
import os
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path

CLASS_SHA256 = "cc7a979c9a16de6f661e2d763d8afb65db32b616ff0e04d3a33ae12eed2e5d75"
COUNTS_URL = ("https://raw.githubusercontent.com/bethgelab/frequency_determines_performance/"
              "11ef009f9d0d9c0d190b4ede58e07d378ef79d32/search_counts/"
              "imagenet_laion400m_integrated_tlemmatized_i0.7_search_counts.json")
CLASSES = None
HF_REPO, HF_REVISION = "ILSVRC/imagenet-1k", "49e2ee26f3810fb5a7536bbf732a7b07389a47b5"
INPUT = Path(os.environ.get("CF_INPUT", "/kaggle/input"))
_SOL = sorted([*INPUT.glob("*/LOC_val_solution.csv"),  # shallow: train has 1.28M files
                *INPUT.glob("*/*/LOC_val_solution.csv")])
COMP = _SOL[0].parent if _SOL else INPUT / "imagenet-object-localization-challenge"
OUT = Path(os.environ.get("CF_OUT", "/kaggle/working"))


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def class_list(wnids):
    import hashlib
    import urllib.request
    names = list(json.load(urllib.request.urlopen(COUNTS_URL)))
    assert len(wnids) == 1000 == len(names) and wnids == sorted(wnids)
    joined = "\n".join(f"{w}\t{n}" for w, n in zip(wnids, names))
    assert hashlib.sha256(joined.encode()).hexdigest() == CLASS_SHA256, "class list mismatch"
    return [[w, n] for w, n in zip(wnids, names)]


def sources():
    """Return (source, [(image_id, label_index, path_or_bytes), ...]) for the 50,000 val images."""
    global CLASSES
    inp = INPUT
    log("inputs:", sorted(str(x) for x in inp.glob("*")) if inp.exists() else "none",
        sorted(str(x) for x in inp.glob("*/*"))[:20] if inp.exists() else "")
    if (COMP / "LOC_val_solution.csv").exists():
        log("source: kaggle competition data")
        wnids = [line.split()[0] for line in open(COMP / "LOC_synset_mapping.txt") if line.strip()]
        CLASSES = class_list(wnids)
        wnid_index = {w: i for i, (w, _) in enumerate(CLASSES)}
        val = COMP / "ILSVRC" / "Data" / "CLS-LOC" / "val"
        with open(COMP / "LOC_val_solution.csv") as f:
            rows = sorted(csv.DictReader(f), key=lambda r: r["ImageId"])
        items = [(r["ImageId"], wnid_index[r["PredictionString"].split()[0]],
                  str(val / f"{r['ImageId']}.JPEG")) for r in rows]
        return "kaggle:imagenet-object-localization-challenge", items
    log("source: hugging face", HF_REPO, HF_REVISION[:7])
    if os.environ.get("CF_IMAGENET_DIR"):
        root = Path(os.environ["CF_IMAGENET_DIR"])
    else:
        from huggingface_hub import snapshot_download
        token = os.environ.get("HF_TOKEN")
        if token is None:
            from kaggle_secrets import UserSecretsClient
            token = UserSecretsClient().get_secret("HF_TOKEN")
        root = Path(snapshot_download(HF_REPO, repo_type="dataset", revision=HF_REVISION, token=token,
                                      allow_patterns=["data/validation-*", "classes.py"],
                                      local_dir="/tmp/inet"))
    import re
    wnids = re.findall(r'"(n\d{8})":', (root / "classes.py").read_text())
    CLASSES = class_list(wnids)
    import pyarrow.parquet as pq
    items = []
    for shard in sorted((root / "data").glob("validation-*.parquet")):
        t = pq.read_table(shard)
        for img, y in zip(t.column("image").to_pylist(), t.column("label").to_pylist()):
            stem = Path(img["path"]).stem
            assert stem.endswith(CLASSES[y][0]), (stem, CLASSES[y][0])
            items.append((stem.rsplit("_", 1)[0], y, img["bytes"]))
    items.sort(key=lambda x: x[0])
    return f"hf:{HF_REPO}@{HF_REVISION}", items


def main():
    try:
        import open_clip  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "open_clip_torch==3.2.0"],
                       check=True)
    OUT.mkdir(parents=True, exist_ok=True)
    import numpy as np
    import torch
    import open_clip
    from PIL import Image
    from open_clip.zero_shot_metadata import OPENAI_IMAGENET_TEMPLATES
    from torch.utils.data import DataLoader, Dataset

    source, items = sources()
    assert len(CLASSES) == 1000 and len({n for _, n in CLASSES}) == 1000
    device = "cuda" if torch.cuda.is_available() else "cpu"
    log("device", device, torch.cuda.get_device_name(0) if device == "cuda" else "")
    model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion400m_e32")
    model = model.to(device).eval()
    tok = open_clip.get_tokenizer("ViT-B-32")
    with torch.no_grad():
        protos = []
        for _, name in CLASSES:
            t = model.encode_text(tok([tpl(name) for tpl in OPENAI_IMAGENET_TEMPLATES]).to(device))
            t = t / t.norm(dim=-1, keepdim=True)
            p = t.mean(0)
            protos.append(p / p.norm())
        text = torch.stack(protos)
        scale = float(model.logit_scale.exp())
    np.save(OUT / "text_protos.npy", text.cpu().numpy())
    assert len(items) == 50000, len(items)
    log("images", len(items))

    class DS(Dataset):
        def __len__(self):
            return len(items)

        def __getitem__(self, i):
            x = items[i][2]
            with (Image.open(x) if isinstance(x, str) else Image.open(BytesIO(x))) as im:
                return preprocess(im.convert("RGB"))

    feats = []
    loader = DataLoader(DS(), batch_size=256, num_workers=os.cpu_count() or 2, shuffle=False)
    with torch.no_grad():
        for k, x in enumerate(loader):
            e = model.encode_image(x.to(device))
            feats.append((e / e.norm(dim=-1, keepdim=True)).float().cpu().numpy())
            if k % 20 == 0:
                log("batch", k, "/", len(loader))
    image = np.concatenate(feats)
    labels = np.array([y for _, y, _ in items])
    ids = [i for i, _, _ in items]
    cos = image @ text.cpu().numpy().T
    z = scale * cos
    z -= z.max(1, keepdims=True)
    prob = np.exp(z)
    prob /= prob.sum(1, keepdims=True)
    top2 = np.argsort(-cos, axis=1)[:, :2]
    pred, msp = top2[:, 0], prob.max(1)
    r = np.arange(len(cos))
    margin = cos[r, top2[:, 0]] - cos[r, top2[:, 1]]
    np.savez_compressed(OUT / "embeddings.npz", image=image.astype(np.float16), ids=np.array(ids),
                        labels=labels)
    with open(OUT / "predictions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "image_id", "true_class", "true_wnid", "predicted_class", "correct",
                    "confidence", "msp", "margin"])
        for i, y, p, s, g in zip(ids, labels, pred, msp, margin):
            w.writerow(["imagenet-1k-val", i, int(y), CLASSES[y][0], int(p), int(p == y),
                        f"{s:.8f}", f"{s:.8f}", f"{g:.8f}"])
    run = dict(source=source, device=device,
               gpu=torch.cuda.get_device_name(0) if device == "cuda" else None,
               logit_scale=scale, images=len(ids), accuracy=float((pred == labels).mean()),
               torch=torch.__version__, open_clip=open_clip.__version__, python=sys.version.split()[0],
               model="ViT-B-32/laion400m_e32", templates=len(OPENAI_IMAGENET_TEMPLATES))
    (OUT / "run.json").write_text(json.dumps(run, indent=2) + "\n")
    log("done", json.dumps(run))


if __name__ == "__main__":
    main()
