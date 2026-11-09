import argparse
import csv
import importlib.metadata
import json
import platform
import subprocess
import time
from pathlib import Path

import numpy as np

from .cache import EmbeddingCache, encode_cached, text_key
from .data import prepare_cifar, prepare_demo, read_manifest, sha256
from .metrics import classification, paired_comparison
from .prompts import conditions, template_groups

BASE_COLUMNS = {"id", "image", "label", "split", "sha256", "path"}
PREDICTION_COLUMNS = ("id", "image", "condition", "gold", "prediction", "correct",
                      "cosine_margin", "error_type", "reviewer", "note")


def write_json(path, obj):
    text = json.dumps(obj, ensure_ascii=False, indent=2, default=str)
    Path(path).write_text(text, encoding="utf-8")


def check_logits(encoder, rows, embeddings, text_embeddings, prompts, count=4):
    """Rebuild logits from exported embeddings + scalars; compare with the model forward pass.

    Fails the run if the exported scalars would not reproduce the model's own logits.
    """
    n = min(count, len(rows))
    forward = encoder.forward_logits([r["path"] for r in rows[:n]], prompts)
    rebuilt = encoder.logit_scale * embeddings[:n] @ text_embeddings[0].T
    if encoder.logit_bias is not None:
        rebuilt = rebuilt + encoder.logit_bias
    diff = float(np.max(np.abs(forward - rebuilt)))
    tolerance = 1e-3 * encoder.logit_scale
    if not diff <= tolerance:
        raise RuntimeError(f"Exported logits differ from forward pass: {diff} > {tolerance}")
    return {"images": n, "template_row": 0, "max_abs_diff": diff, "tolerance": tolerance}


def run(args):
    import torch
    from .model import Encoder

    if args.batch_size < 1 or args.cache_chunk < 1:
        raise ValueError("batch-size and cache-chunk must be positive")
    classes, rows = read_manifest(args.manifest)
    rows = [r for r in rows if r["split"] == args.split]
    if not rows:
        raise ValueError(f"No images for split={args.split}")
    # Extra manifest columns (e.g. domain, source) are copied into predictions.csv.
    extra_columns = [k for k in rows[0] if k not in BASE_COLUMNS]
    clash = set(extra_columns) & set(PREDICTION_COLUMNS)
    if clash:
        raise ValueError(f"Manifest columns clash with prediction columns: {sorted(clash)}")
    config = json.loads(Path(args.config).read_text())
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    started = time.time()
    write_json(out / "status.json", {"state": "running"})
    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    encoder = Encoder(config, device)
    caches = {kind: EmbeddingCache(args.cache_dir, encoder.namespace(kind)) if args.cache_dir
              else None for kind in ("image", "text")}
    embeddings, image_stats = encode_cached(
        [r["sha256"] for r in rows], [r["path"] for r in rows],
        lambda items: encoder.images(items, args.batch_size), caches["image"], args.cache_chunk)
    np.save(out / "image_embeddings.npy", embeddings)
    class_ids = [c["id"] for c in classes]
    y = np.array([class_ids.index(r["label"]) for r in rows])
    pools = conditions(classes)
    all_text = list(dict.fromkeys(t for pool in pools.values() for group in pool for t in group))
    lengths = encoder.token_lengths(all_text)
    features, text_stats = encode_cached(
        [text_key(t) for t in all_text], all_text,
        lambda items: encoder.texts(items, args.batch_size), caches["text"], args.cache_chunk)
    lookup = dict(zip(all_text, features))
    # Row p = one (language, template); shape P x C x D, class order = classes.json.
    groups = template_groups(classes)
    text_embeddings = np.stack([[lookup[t] for t in g["prompts"]] for g in groups])
    np.save(out / "text_embeddings.npy", text_embeddings.astype(np.float32))
    forward_check = check_logits(encoder, rows, embeddings, text_embeddings,
                                 groups[0]["prompts"])
    preds, metrics, prediction_rows, scores = {}, {}, [], {}
    for name, pool in pools.items():
        # Normalize each prompt first, mean across templates, normalize class prototype again.
        prototype = np.mean([[lookup[t] for t in group] for group in pool], axis=0)
        prototype /= np.maximum(np.linalg.norm(prototype, axis=-1, keepdims=True), 1e-12)
        score = embeddings @ prototype.T
        pred = score.argmax(axis=1)
        preds[name], scores[name] = pred, score
        metrics[name] = classification(y, pred, len(classes))
        for i, r in enumerate(rows):
            order = np.argsort(-score[i], kind="stable")
            prediction_rows.append(dict(id=r["id"], image=r["image"],
                                        **{k: r[k] for k in extra_columns}, condition=name,
                                        gold=r["label"], prediction=class_ids[pred[i]],
                                        correct=int(pred[i] == y[i]),
                                        cosine_margin=float(score[i, order[0]] - score[i, order[1]]),
                                        error_type="", reviewer="", note=""))
    comparisons = {}
    pairs = [("en_t0", "vi_t0"), ("en_ensemble", "vi_ensemble"),
             ("vi_t0", "vi_nodiac_t0"), ("vi_ensemble", "vi_nodiac_ensemble"),
             ("en_t0", "en_ensemble"), ("vi_t0", "vi_ensemble")]
    for a, b in pairs:
        comparisons[f"{a} -> {b}"] = paired_comparison(y, preds[a], preds[b], args.seed)
    sensitivity = {lang: {
        "single_template_accuracy_range": float(np.ptp([
            metrics[f"{lang}_t{i}"]["accuracy"] for i in range(3)])),
        "all_three_predictions_agree": float(np.mean(
            (preds[f"{lang}_t0"] == preds[f"{lang}_t1"]) &
            (preds[f"{lang}_t1"] == preds[f"{lang}_t2"])))
    } for lang in ("en", "vi", "vi_nodiac")}
    manifest = Path(args.manifest).resolve()
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    git_status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
    provenance = {
        "config": config, "resolved_model_revision": encoder.revision, "device": device,
        "seed": args.seed, "batch_size": args.batch_size, "split": args.split,
        "manifest_sha256": sha256(manifest),
        "classes_sha256": sha256(manifest.parent / "classes.json"),
        "config_sha256": sha256(args.config), "class_order": class_ids,
        "image_order": [r["id"] for r in rows],
        "image_sha256": {r["id"]: r["sha256"] for r in rows},
        "source": json.loads((manifest.parent / "source.json").read_text())
        if (manifest.parent / "source.json").exists() else "not provided",
        "git_commit": git.stdout.strip() or None,
        "git_dirty": bool(git_status.stdout.strip()) if git_status.returncode == 0 else None,
        "source_code_sha256": {p.name: sha256(p) for p in Path(__file__).parent.glob("*.py")},
        "python": platform.python_version(), "platform": platform.platform(),
        "packages": {k: importlib.metadata.version(k) for k in
                     ("torch", "torchvision", "transformers", "numpy", "Pillow")},
        "score_semantics": "scores.npz holds normalized embedding cosine; model logits are "
                           "reconstructed via model_meta.json; neither is a calibrated probability",
        "embedding_cache": None if not args.cache_dir else {
            "root": str(Path(args.cache_dir).resolve()),
            "image": {"namespace": caches["image"].key, **image_stats},
            "text": {"namespace": caches["text"].key, **text_stats}},
        "elapsed_seconds": time.time() - started,
    }
    write_json(out / "provenance.json", provenance)
    write_json(out / "model_meta.json", encoder.meta() | {
        "embedding_dim": int(embeddings.shape[1]),
        "logits_formula": "logits = logit_scale * image_embeddings @ text_embeddings[p].T"
                          " + (logit_bias if not null else 0)",
        "notes": "Embeddings are L2-normalized. CLIP is trained with softmax over logit_scale * "
                 "cosine; SigLIP families with a per-pair sigmoid over logit_scale * cosine + "
                 "logit_bias. The bias does not change per-image softmax or argmax.",
        "forward_check": forward_check,
    })
    write_json(out / "text_index.json", {
        "file": "text_embeddings.npy", "axes": ["template_row", "class", "embedding_dim"],
        "class_order": class_ids,
        "rows": [dict(row=p, **g) for p, g in enumerate(groups)],
    })
    write_json(out / "prompts.json", {"conditions": pools,
                                     "token_lengths": dict(zip(all_text, lengths))})
    write_json(out / "metrics.json", {"conditions": metrics, "paired": comparisons,
                                     "prompt_sensitivity": sensitivity})
    np.savez_compressed(out / "scores.npz", **scores)
    with (out / "predictions.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(prediction_rows[0]))
        writer.writeheader()
        writer.writerows(prediction_rows)
    report = ["# Engineering pilot results", "",
              f"Model: {config['model_id']}; split: {args.split}; images: {len(rows)}.",
              "These results do not establish a Vietnamese cultural gap or publication novelty.",
              "", "| Condition | Accuracy | Macro F1 |", "|---|---:|---:|"]
    report += [f"| {k} | {v['accuracy']:.4f} | {v['macro_f1']:.4f} |"
               for k, v in metrics.items()]
    report += ["", "Paired differences: b minus a; CI is an image bootstrap, not variation across seeds.",
               "Tiny smoke samples give unreliable intervals. Inspect metrics.json for counts and CI."]
    (out / "report.md").write_text("\n".join(report) + "\n")
    write_json(out / "status.json", {"state": "complete"})
    print(f"Complete: {out / 'report.md'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("prepare-demo")
    demo.add_argument("--output", required=True)
    prepare = sub.add_parser("prepare-cifar")
    prepare.add_argument("--output", required=True)
    prepare.add_argument("--per-class", type=int, default=20)
    prepare.add_argument("--seed", type=int, default=42)
    prepare.add_argument("--split", choices=("dev", "test"), default="dev")
    validate = sub.add_parser("validate")
    validate.add_argument("manifest")
    evaluate = sub.add_parser("run")
    evaluate.add_argument("--config", required=True)
    evaluate.add_argument("--manifest", required=True)
    evaluate.add_argument("--output", required=True)
    evaluate.add_argument("--split", choices=("dev", "test"), default="dev")
    evaluate.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto")
    evaluate.add_argument("--batch-size", type=int, default=16)
    evaluate.add_argument("--seed", type=int, default=42)
    evaluate.add_argument("--cache-dir", default=None,
                          help="Reuse/resume embeddings here (e.g. a Google Drive folder)")
    evaluate.add_argument("--cache-chunk", type=int, default=512,
                          help="Items encoded per cache shard; at most one chunk is lost on crash")
    for name in ('fit-selectors', 'apply-selectors'):
        selector = sub.add_parser(name)
        selector.add_argument('--run', required=True)
        selector.add_argument('--output', required=True)
        selector.add_argument('--config' if name == 'fit-selectors' else '--artifact', required=True)
    args = parser.parse_args()
    if args.command in ('fit-selectors', 'apply-selectors'):
        from .selectors import apply_selectors, fit_selectors
        if args.command == 'fit-selectors':
            fit_selectors(args.run, args.config, args.output)
        else:
            apply_selectors(args.run, args.artifact, args.output)
    elif args.command == "prepare-demo":
        print(prepare_demo(args.output))
    elif args.command == "prepare-cifar":
        print(prepare_cifar(args.output, args.per_class, args.seed, args.split))
    elif args.command == "validate":
        classes, rows = read_manifest(args.manifest)
        print(f"Valid: {len(rows)} images, {len(classes)} classes")
    else:
        try:
            run(args)
        except Exception as exc:
            # Do not mark an existing completed output as failed on an overwrite attempt.
            status = Path(args.output) / "status.json"
            if status.exists() and json.loads(status.read_text()).get("state") == "running":
                write_json(status, {"state": "failed", "error": str(exc)})
            raise
