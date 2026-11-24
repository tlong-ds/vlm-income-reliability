import csv
import hashlib
import json
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

LABELS_EN = ["airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse",
             "ship", "truck"]
LABELS_VI = ["máy bay", "ô tô", "chim", "mèo", "hươu", "chó", "ếch", "ngựa",
             "tàu thủy", "xe tải"]


def prepare_demo(out):
    """Official gallery examples, deliberately not a randomly sampled benchmark."""
    out = Path(out)
    if (out / "manifest.csv").exists():
        raise FileExistsError(f"Refusing to overwrite {out}; use a new directory")
    expected = {f"{en}{n}.png" for en in LABELS_EN for n in (1, 2)}
    if out.exists():
        if any(p.name != "images" for p in out.iterdir()):
            raise ValueError("Incomplete demo directory contains unexpected files")
        if (out / "images").exists() and any(
            p.name not in expected for p in (out / "images").iterdir()
        ):
            raise ValueError("Incomplete demo contains unexpected image files")
    (out / "images").mkdir(parents=True, exist_ok=True)
    classes = [dict(id=str(i), en=en, vi=vi)
               for i, (en, vi) in enumerate(zip(LABELS_EN, LABELS_VI))]
    tasks = [(i, en, n) for i, en in enumerate(LABELS_EN) for n in (1, 2)]

    def download(task):
        i, en, n = task
        name = f"{en}{n}.png"
        url = f"https://cave.cs.toronto.edu/kriz/cifar-10-sample/{name}"
        path = out / "images" / name
        if path.exists():
            with Image.open(path) as image:
                image.verify()
        else:
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(url, timeout=20) as response:
                        content = response.read()
                    path.write_bytes(content)
                    with Image.open(path) as image:
                        image.verify()
                    break
                except (OSError, urllib.error.URLError):
                    if attempt == 2:
                        raise
                    time.sleep(1)
        return dict(id=f"gallery-{en}-{n}", image=f"images/{name}", label=str(i),
                    split="dev", sha256=sha256(out / "images" / name)), url

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(download, tasks))
    with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0][0]))
        writer.writeheader()
        writer.writerows(row for row, _ in results)
    (out / "classes.json").write_text(json.dumps(classes, ensure_ascii=False, indent=2))
    (out / "source.json").write_text(json.dumps({
        "dataset": "CIFAR-10 official gallery", "purpose": "smoke only, curated examples",
        "original_split": "unknown; never use these images as a held-out test set",
        "urls": [url for _, url in results], "labels_vi_status": "team review pending",
        "redistribution": "Do not redistribute images without checking original terms",
    }, indent=2))
    return out / "manifest.csv"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_manifest(path):
    """Paths are relative to the manifest; class order comes only from classes.json."""
    path = Path(path).resolve()
    classes = json.loads((path.parent / "classes.json").read_text())
    ids = [c["id"] for c in classes]
    if len(ids) < 2 or len(ids) != len(set(ids)):
        raise ValueError("Need >=2 classes with unique ids")
    for c in classes:
        if not all(isinstance(c.get(k), str) and c[k].strip() for k in ("id", "en", "vi")):
            raise ValueError("Each class needs nonempty string id, en and vi")
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Empty manifest or duplicate sample id")
    seen = set()
    for r in rows:
        if r["label"] not in ids or r["split"] not in ("dev", "test"):
            raise ValueError(f"Invalid label/split for {r['id']}")
        image_path = (path.parent / r["image"]).resolve()
        digest = sha256(image_path)
        if digest != r["sha256"]:
            raise ValueError(f"Image hash mismatch: {r['id']}")
        if digest in seen:
            raise ValueError(f"Duplicate image content: {r['id']}")
        seen.add(digest)
        with Image.open(image_path) as image:
            image.verify()
        r["path"] = image_path
    return classes, rows


def prepare_cifar(out, per_class, seed, split):
    from torchvision.datasets import CIFAR10

    if not 1 <= per_class <= (5000 if split == "dev" else 1000):
        raise ValueError("per-class outside CIFAR-10 split capacity")
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}; use a new directory")
    # Train images supply dev experiments; official test images remain held out.
    dataset = CIFAR10(str(out.parent / "downloads"), train=split == "dev", download=True)
    classes = [dict(id=str(i), en=en, vi=vi)
               for i, (en, vi) in enumerate(zip(dataset.classes, LABELS_VI))]
    rng = np.random.default_rng(seed)
    targets = np.asarray(dataset.targets)
    indices = sorted(int(i) for label in range(10) for i in
                     rng.choice(np.flatnonzero(targets == label), per_class, replace=False))
    (out / "images").mkdir(parents=True)
    rows = []
    for i in indices:
        image, label = dataset[i]
        name = f"images/{i:05d}.png"
        image.save(out / name)
        rows.append(dict(id=f"cifar10-{'train' if split == 'dev' else 'test'}-{i}",
                         image=name, label=str(label), split=split, sha256=sha256(out / name)))
    with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (out / "classes.json").write_text(json.dumps(classes, ensure_ascii=False, indent=2))
    (out / "source.json").write_text(json.dumps({
        "dataset": "CIFAR-10", "url": "https://www.cs.toronto.edu/~kriz/cifar.html",
        "original_split": "train" if split == "dev" else "test",
        "per_class": per_class, "sampling_seed": seed,
        "purpose": "engineering pilot; not Vietnamese cultural evaluation",
        "labels_vi_status": "initial manual translations; team review pending",
        "redistribution": "Images downloaded locally; consult original dataset terms before sharing",
    }, indent=2))
    return out / "manifest.csv"
