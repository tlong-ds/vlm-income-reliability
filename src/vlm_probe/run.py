"""Encode a dataset (all rows, or one split) with one frozen model, write the run folder, and
read it back. Splits/roles that live in protocol/ are joined at analysis time, so one run per
(checkpoint, dataset, prompt pool) serves every analysis variant.

A run folder holds four files:
  embeddings.npz   image: N x D, text: P x C x D (L2-normalized, float32)
  run.json         model + logit scalars, class/image order, prompt rows, provenance
  predictions.csv  one row per (image, condition), for error analysis
  metrics.json     accuracy / macro F1 per condition, paired language comparisons
It is written to `<output>.partial` and renamed at the end, so a folder that exists is complete.
"""
import csv
import importlib.metadata
import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .data import MANIFEST_COLUMNS, read_manifest, sha256
from .metrics import classification, paired_bootstrap
from .prompts import conditions, load_pool, prompt_rows

PREDICTION_COLUMNS = ("condition", "gold", "prediction", "correct", "cosine_margin",
                      "error_type", "reviewer", "note")
PAIRS = [("en_t0", "vi_t0"), ("en_ensemble", "vi_ensemble"),
         ("vi_t0", "vi_nodiac_t0"), ("vi_ensemble", "vi_nodiac_ensemble")]
CACHE_CHUNK = 512  # images encoded between cache saves; a crash loses at most one chunk


def encode_images(encoder, rows, batch_size, cache_file=None):
    """Image embeddings in row order.

    With cache_file (one per checkpoint), vectors are keyed by image SHA-256 and the file is
    saved after every chunk: a disconnected Colab run resumes where it stopped.
    """
    if cache_file is None:
        return encoder.encode_images([r["path"] for r in rows], batch_size)
    file, store = Path(cache_file), {}
    if file.exists():
        with np.load(file) as f:
            store = dict(zip(f["keys"].tolist(), f["vectors"]))
    todo = list({r["sha256"]: r for r in rows if r["sha256"] not in store}.values())
    print(f"Cache {file.name}: {len(rows) - len(todo)} cached, {len(todo)} to encode")
    for i in range(0, len(todo), CACHE_CHUNK):
        part = todo[i:i + CACHE_CHUNK]
        vectors = encoder.encode_images([r["path"] for r in part], batch_size)
        store.update(zip([r["sha256"] for r in part], vectors))
        file.parent.mkdir(parents=True, exist_ok=True)
        tmp = file.with_suffix(".tmp.npz")
        np.savez(tmp, keys=np.array(list(store)), vectors=np.stack(list(store.values())))
        os.replace(tmp, file)  # never leave a half-written cache file
    return np.stack([store[r["sha256"]] for r in rows])


def check_logits(encoder, paths, prompts, image_emb, text_emb):
    """The exported scalars must reproduce the model's own logits (first 4 images, row 0)."""
    rebuilt = encoder.logit_scale * image_emb @ text_emb.T + (encoder.logit_bias or 0.0)
    diff = float(np.abs(encoder.logits(paths, prompts) - rebuilt).max())
    tolerance = 1e-3 * encoder.logit_scale
    if diff > tolerance:
        raise RuntimeError(f"Rebuilt logits differ from forward pass by {diff} > {tolerance}")
    return {"images": len(paths), "max_abs_diff": diff, "tolerance": tolerance}


def git_state():
    def git(*args):
        result = subprocess.run(["git", *args], capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None
    status = git("status", "--porcelain", "--untracked-files=no")  # edits to tracked files
    return {"commit": git("rev-parse", "HEAD"), "dirty": None if status is None else bool(status)}


def run(config, manifest, output, split=None, device="auto", batch_size=16, cache_dir=None,
        seed=42, prompts_file=None):
    """split=None encodes every manifest row; prompts_file is a pool JSON (None: DEFAULT_POOL)."""
    from .model import Encoder

    classes, rows = read_manifest(manifest)
    if split is not None:
        rows = [r for r in rows if r.get("split", "dev") == split]
    if not rows:
        raise ValueError(f"No images with split={split}")
    pool = load_pool(prompts_file)
    prompt_table = prompt_rows(classes, pool)  # fails early if class names are missing
    extra = [k for k in rows[0] if k not in (*MANIFEST_COLUMNS, "path")]
    if set(extra) & {"id", "image", *PREDICTION_COLUMNS}:
        raise ValueError(f"Manifest columns clash with predictions.csv: {extra}")
    out = Path(output)
    if out.exists():
        raise FileExistsError(f"{out} exists; use a new output folder")
    tmp = out.with_name(out.name + ".partial")
    shutil.rmtree(tmp, ignore_errors=True)  # leftover from a crashed run
    tmp.mkdir(parents=True)

    cfg = json.loads(Path(config).read_text())
    if device == "auto":
        import torch
        device = "cuda" if torch.cuda.is_available() else \
            "mps" if torch.backends.mps.is_available() else "cpu"
    encoder = Encoder(cfg["model_id"], cfg["revision"], device)
    cache_file = None if cache_dir is None else \
        Path(cache_dir) / f"{cfg['model_id'].replace('/', '__')}@{cfg['revision']}.npz"

    image_emb = encode_images(encoder, rows, batch_size, cache_file)
    prompts = prompt_table
    flat = [p for row in prompts for p in row["prompts"]]
    text_emb = encoder.encode_texts(flat).reshape(len(prompts), len(classes), -1)
    check = check_logits(encoder, [r["path"] for r in rows[:4]], prompts[0]["prompts"],
                         image_emb[:4], text_emb[0])
    np.savez(tmp / "embeddings.npz", image=image_emb, text=text_emb)

    class_ids = [c["id"] for c in classes]
    table, metrics = evaluate(image_emb, text_emb, prompts, class_ids, rows, extra, seed)

    manifest = Path(manifest).resolve()
    source = manifest.parent / "source.json"
    info = {
        "model": {"id": cfg["model_id"], "revision": cfg["revision"], "family": encoder.family,
                  "logit_scale": encoder.logit_scale, "logit_bias": encoder.logit_bias,
                  "resolved_revision": encoder.resolved_revision,
                  "image_processor": encoder.image_processor},
        "split": split, "device": device, "batch_size": batch_size, "image_cache": cache_file,
        "classes": class_ids,
        "images": [{"id": r["id"], "label": r["label"], "sha256": r["sha256"],
                    **{k: r[k] for k in extra}} for r in rows],
        "prompts": prompts,
        "prompt_pool": pool,
        "prompt_pool_file": None if prompts_file is None else str(Path(prompts_file).resolve()),
        "forward_check": check,
        "data": {"manifest_sha256": sha256(manifest),
                 "classes_sha256": sha256(manifest.parent / "classes.json"),
                 "source": json.loads(source.read_text()) if source.exists() else None},
        "git": git_state(),
        "packages": {p: importlib.metadata.version(p)
                     for p in ("torch", "transformers", "numpy", "Pillow")},
    }
    finish(tmp, out, info, metrics, table)
    print(f"\n{cfg['model_id']} | {split or 'all'} | {len(rows)} images -> {out}")
    for name, m in metrics["conditions"].items():
        print(f"  {name:20s} acc {m['accuracy']:.3f}  macro-F1 {m['macro_f1']:.3f}")
    return out


def evaluate(image_emb, text_emb, prompts, class_ids, rows, extra, seed):
    """predictions.csv rows and metrics.json for every condition. rows: id, image, label, extra."""
    y = np.array([class_ids.index(r["label"]) for r in rows])
    preds, metrics, table = {}, {}, []
    for name, idx in conditions(prompts).items():
        # Ensemble = mean of the templates' embeddings, renormalized (one prototype per class).
        proto = text_emb[idx].mean(axis=0)
        proto /= np.linalg.norm(proto, axis=-1, keepdims=True)
        cosine = image_emb @ proto.T
        pred = preds[name] = cosine.argmax(axis=1)
        metrics[name] = classification(y, pred, len(class_ids))
        top2 = np.sort(cosine, axis=1)[:, -2:]
        for i, r in enumerate(rows):
            table.append({"id": r["id"], "image": r["image"], **{k: r[k] for k in extra},
                          "condition": name, "gold": r["label"], "prediction": class_ids[pred[i]],
                          "correct": int(pred[i] == y[i]),
                          "cosine_margin": float(top2[i, 1] - top2[i, 0]),
                          "error_type": "", "reviewer": "", "note": ""})
    paired = {f"{a} -> {b}": paired_bootstrap(y, preds[a], preds[b], seed) for a, b in PAIRS
              if a in preds and b in preds}
    return table, {"conditions": metrics, "paired_b_minus_a": paired}


def finish(tmp, out, info, metrics, table):
    write_json(tmp / "run.json", info)
    write_json(tmp / "metrics.json", metrics)
    with (tmp / "predictions.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    tmp.rename(out)


def merge_runs(parts, output, seed=42):
    """One run from runs over batches of the same dataset with the same model, classes and
    prompts (e.g. image batches fetched in turn because the disk cannot hold all of them).

    A repeated image id must have the same hash and embedding; the first copy is kept.
    Predictions and metrics are recomputed from the merged embeddings; run.json keeps every
    part's data provenance and forward_check.
    """
    out = Path(output)
    if out.exists():
        raise FileExistsError(f"{out} exists; use a new output folder")
    runs = [load_run(p) for p in parts]
    first = runs[0]
    keys = list(first.extra)
    for r in runs[1:]:
        for k in ("model", "classes", "prompts", "prompt_pool"):
            if r.info.get(k) != first.info.get(k):
                raise ValueError(f"{r.path}: '{k}' differs from {first.path}")
        if not np.allclose(r.text_emb, first.text_emb, atol=1e-4):
            raise ValueError(f"{r.path}: text embeddings differ from {first.path}")
        if list(r.extra) != keys:
            raise ValueError(f"{r.path}: manifest columns differ from {first.path}")
        source, ref = (r.info["data"].get("source") or {}), (first.info["data"].get("source") or {})
        if any(source.get(k) != ref.get(k) for k in ("class_map_sha256", "metadata_sha256")):
            raise ValueError(f"{r.path}: built from a different class map or metadata")
    seen, images, vectors, rows = {}, [], [], []
    for r in runs:
        with (r.path / "predictions.csv").open(newline="", encoding="utf-8") as f:
            paths = {row["id"]: row["image"] for row in csv.DictReader(f)}
        for i, image in enumerate(r.info["images"]):
            if image["id"] in seen:
                j = seen[image["id"]]
                if images[j]["sha256"] != image["sha256"] or \
                        not np.allclose(vectors[j], r.image_emb[i], atol=1e-4):
                    raise ValueError(f"Image {image['id']} differs between parts")
                continue
            seen[image["id"]] = len(images)
            images.append(image)
            vectors.append(r.image_emb[i])
            rows.append({**image, "image": paths[image["id"]]})
    image_emb = np.stack(vectors)
    table, metrics = evaluate(image_emb, first.text_emb, first.prompts, first.class_ids, rows,
                              keys, seed)
    tmp = out.with_name(out.name + ".partial")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    np.savez(tmp / "embeddings.npz", image=image_emb, text=first.text_emb)
    checks = [r.info["forward_check"] for r in runs]
    info = {**first.info, "images": images,
            "forward_check": {"parts": checks,
                              "max_abs_diff": max(c["max_abs_diff"] for c in checks),
                              "tolerance": min(c["tolerance"] for c in checks)},
            "image_cache": [r.info.get("image_cache") for r in runs],
            "data": {"source": first.info["data"].get("source"),
                     "parts": [r.info["data"] for r in runs]},
            "merged_from": [{"run": str(r.path.resolve()), "images": len(r.image_ids),
                             "git": r.info.get("git")} for r in runs],
            "git": git_state()}
    finish(tmp, out, info, metrics, table)
    print(f"Merged {len(runs)} runs: {len(images)} images -> {out}")
    return out


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


@dataclass(frozen=True)
class Run:
    path: Path
    image_ids: list        # N, row order of image_emb
    class_ids: list        # C, class axis of text_emb
    labels: np.ndarray     # N gold indices into class_ids
    image_emb: np.ndarray  # N x D
    text_emb: np.ndarray   # P x C x D
    prompts: list          # P dicts: language, template, condition, prompts
    extra: dict            # extra manifest columns, e.g. {"domain": [...]}
    info: dict             # full run.json

    def template_rows(self, language):
        """Rows of text_emb for one language of the run's prompt pool (e.g. 'en')."""
        return [p for p, row in enumerate(self.prompts) if row["language"] == language]

    def logits(self, rows=None):
        """P' x N x C model logits. Not calibrated probabilities; the bias does not change
        per-image softmax or argmax."""
        text = self.text_emb if rows is None else self.text_emb[rows]
        model = self.info["model"]
        cosine = np.einsum("nd,pcd->pnc", self.image_emb, text)
        return model["logit_scale"] * cosine + (model["logit_bias"] or 0.0)


def load_run(path):
    path = Path(path)
    info = json.loads((path / "run.json").read_text(encoding="utf-8"))
    with np.load(path / "embeddings.npz") as f:
        image_emb, text_emb = f["image"], f["text"]
    images, classes = info["images"], info["classes"]
    if len(image_emb) != len(images) or text_emb.shape[:2] != (len(info["prompts"]), len(classes)):
        raise ValueError(f"Embedding shapes {image_emb.shape}, {text_emb.shape} do not match "
                         f"{len(images)} images, {len(info['prompts'])} x {len(classes)} prompts")
    extra = {k: [im[k] for im in images] for k in images[0] if k not in ("id", "label", "sha256")}
    return Run(path, [im["id"] for im in images], classes,
               np.array([classes.index(im["label"]) for im in images]),
               image_emb, text_emb, info["prompts"], extra, info)
