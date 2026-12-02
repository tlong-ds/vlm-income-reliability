"""Rebuild a finished run after a class-map rename, reusing its image embeddings.

Only the text side changes: every prompt whose class name differs between the run and the given
class_map.csv is re-encoded with the run's own checkpoint (same model id and revision). Before
that, the run's old prompts for the renamed classes are re-encoded and must reproduce the stored
text embeddings, so the local checkpoint is the one the run used. Predictions and metrics are
recomputed; run.json records the rename and the new class_map.csv hash, so `vlm-probe analyze`
accepts the new run only with the new class map.

    uv run --locked python experiments/e1_core/workflows/e1_relabel_class.py \
        --run <runs>/clip_l14__dollarstreet__en3 --class-map <protocol>/class_map.csv \
        --output <new_runs>/clip_l14__dollarstreet__en3
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from vlm_probe.data import sha256
from vlm_probe.prompts import prompt_rows
from vlm_probe.run import evaluate, finish, git_state, load_run

TOLERANCE = 1e-3  # max abs difference per embedding coordinate (unit vectors)


def class_names(class_map):
    """class_id -> {language: name} from the kept rows; one name per class and language."""
    names = {}
    with open(class_map, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["keep"].strip() != "1":
                continue
            entry = {k: r[k] for k in ("en", "vi") if r.get(k, "").strip()}
            if names.setdefault(r["class_id"], entry) != entry:
                raise ValueError(f"{r['class_id']}: rows of class_map.csv give different names")
    return names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--class-map", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    if a.output.exists():
        raise FileExistsError(f"{a.output} exists; use a new output folder")

    run = load_run(a.run)
    names = class_names(a.class_map)
    missing = [c for c in run.class_ids if c not in names]
    if missing:
        raise ValueError(f"Run classes missing from {a.class_map}: {missing}")
    classes = [{"id": c, **names[c]} for c in run.class_ids]
    prompts = prompt_rows(classes, run.info["prompt_pool"])
    if [(p["language"], p["template"]) for p in prompts] != \
            [(p["language"], p["template"]) for p in run.prompts]:
        raise ValueError("Prompt rows do not line up with the run")
    changed = sorted({c for p, q in zip(run.prompts, prompts)
                      for c, old, new in zip(range(len(classes)), p["prompts"], q["prompts"])
                      if old != new})
    if not changed:
        raise ValueError("No class name differs from the run; nothing to rebuild")

    from vlm_probe.model import Encoder
    model = run.info["model"]
    encoder = Encoder(model["id"], model["revision"], a.device)
    text = run.text_emb.copy()
    old = [p["prompts"][c] for p in run.prompts for c in changed]
    check = float(np.abs(encoder.encode_texts(old) -
                         np.stack([run.text_emb[i, c] for i in range(len(run.prompts))
                                   for c in changed])).max())
    if check > TOLERANCE:
        raise RuntimeError(f"Local checkpoint does not reproduce the run's text embeddings: {check}")
    new = encoder.encode_texts([p["prompts"][c] for p in prompts for c in changed])
    for k, (i, c) in enumerate((i, c) for i in range(len(prompts)) for c in changed):
        text[i, c] = new[k]

    with (a.run / "predictions.csv").open(newline="", encoding="utf-8") as f:
        image_of = {r["id"]: r["image"] for r in csv.DictReader(f)}
    keys = list(run.extra)
    rows = [{**im, "image": image_of[im["id"]]} for im in run.info["images"]]
    table, metrics = evaluate(run.image_emb, text, prompts, run.class_ids, rows, keys, seed=42)

    tmp = a.output.with_name(a.output.name + ".partial")
    tmp.mkdir(parents=True)
    np.savez(tmp / "embeddings.npz", image=run.image_emb, text=text)
    data = json.loads(json.dumps(run.info["data"]))
    data.setdefault("source", {})["class_map_sha256"] = sha256(a.class_map)
    info = {**run.info, "prompts": prompts, "data": data, "git": git_state(),
            "relabel": {"from_run": a.run.name,
                        "from_class_map_sha256": run.info["data"]["source"].get("class_map_sha256"),
                        "classes": {run.class_ids[c]: {"old": run.prompts[0]["prompts"][c],
                                                       "new": prompts[0]["prompts"][c]}
                                    for c in changed},
                        "text_check_max_abs_diff": check, "device": a.device}}
    finish(tmp, a.output, info, metrics, table)
    before = json.loads((a.run / "metrics.json").read_text())["conditions"]
    print(f"{a.output.name}: renamed {[run.class_ids[c] for c in changed]}, check {check:.2e}")
    for name, m in metrics["conditions"].items():
        print(f"  {name:12s} acc {before[name]['accuracy']:.4f} -> {m['accuracy']:.4f}")


if __name__ == "__main__":
    main()
