"""Dataset manifest: manifest.csv + classes.json (+ optional source.json) in one folder."""
import csv
import hashlib
import json
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

MANIFEST_COLUMNS = ("id", "image", "label", "sha256")
SPLITS = ("dev", "test")  # optional `split` column; Dollar Street roles live in protocol/ instead
CIFAR_VI = ["máy bay", "ô tô", "chim", "mèo", "hươu", "chó", "ếch", "ngựa", "tàu thủy", "xe tải"]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_manifest(path):
    """Validate and load a manifest. Class order comes only from classes.json.
    Each returned row gets `path`, the absolute image path."""
    path = Path(path).resolve()
    classes = json.loads((path.parent / "classes.json").read_text(encoding="utf-8"))
    ids = [c["id"] for c in classes]
    if len(ids) < 2 or len(set(ids)) != len(ids):
        raise ValueError("Need at least 2 classes with unique ids")
    if not all(str(c.get("en", "")).strip() for c in classes):
        raise ValueError("Every class needs a non-empty en name")  # other languages: prompts.py
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Empty manifest or duplicate sample id")
    seen = set()
    for r in rows:
        if r["label"] not in ids or r.get("split", "dev") not in SPLITS:
            raise ValueError(f"Invalid label/split for {r['id']}")
        r["path"] = path.parent / r["image"]
        digest = sha256(r["path"])
        if digest != r["sha256"]:
            raise ValueError(f"Image hash mismatch: {r['id']}")
        if digest in seen:  # identical file twice, e.g. leaked between dev and test
            raise ValueError(f"Duplicate image content: {r['id']}")
        seen.add(digest)
        with Image.open(r["path"]) as image:
            image.verify()
    return classes, rows


def write_dataset(out, classes, rows, source):
    with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / "classes.json").write_text(json.dumps(classes, ensure_ascii=False, indent=2), "utf-8")
    (out / "source.json").write_text(json.dumps(source, ensure_ascii=False, indent=2), "utf-8")
    return out / "manifest.csv"


def prepare_demo(out):
    """20 official CIFAR-10 gallery images. Smoke test only, not a benchmark."""
    out = Path(out)
    (out / "images").mkdir(parents=True, exist_ok=False)
    labels = ["airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship",
              "truck"]
    rows = []
    for i, name in enumerate(labels):
        for n in (1, 2):
            file = out / "images" / f"{name}{n}.png"
            url = f"https://cave.cs.toronto.edu/kriz/cifar-10-sample/{file.name}"
            with urllib.request.urlopen(url, timeout=30) as response:
                file.write_bytes(response.read())
            rows.append(dict(id=f"gallery-{name}-{n}", image=f"images/{file.name}",
                             label=str(i), split="dev", sha256=sha256(file)))
    classes = [dict(id=str(i), en=en, vi=vi) for i, (en, vi) in enumerate(zip(labels, CIFAR_VI))]
    return write_dataset(out, classes, rows, {
        "dataset": "CIFAR-10 official gallery", "purpose": "smoke test only",
        "url": "https://cave.cs.toronto.edu/kriz/cifar-10-sample/"})


def prepare_cifar(out, per_class, seed, split):
    """Random CIFAR-10 sample: dev comes from the train set, test from the official test set."""
    from torchvision.datasets import CIFAR10

    out = Path(out)
    (out / "images").mkdir(parents=True, exist_ok=False)
    dataset = CIFAR10(str(out.parent / "downloads"), train=split == "dev", download=True)
    targets = np.asarray(dataset.targets)
    rng = np.random.default_rng(seed)
    indices = sorted(int(i) for c in range(10)
                     for i in rng.choice(np.flatnonzero(targets == c), per_class, replace=False))
    rows = []
    for i in indices:
        image, label = dataset[i]
        name = f"images/{i:05d}.png"
        image.save(out / name)
        rows.append(dict(id=f"cifar10-{split}-{i}", image=name, label=str(label), split=split,
                         sha256=sha256(out / name)))
    classes = [dict(id=str(i), en=en, vi=vi)
               for i, (en, vi) in enumerate(zip(dataset.classes, CIFAR_VI))]
    return write_dataset(out, classes, rows, {
        "dataset": "CIFAR-10", "url": "https://www.cs.toronto.edu/~kriz/cifar.html",
        "original_split": "train" if split == "dev" else "test", "per_class": per_class,
        "seed": seed, "purpose": "engineering pilot, not cultural evaluation"})
