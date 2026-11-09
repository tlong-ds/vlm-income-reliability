"""Read a finished run directory through one validated entry point.

Selectors, analysis notebooks and reproduction checks should load runs with `load_run` instead
of re-implementing the file layout, so a change to the output contract fails in one place.
"""
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# Columns written by `vlm-probe run`; any other predictions.csv column came from the manifest.
PREDICTION_COLUMNS = ("id", "image", "condition", "gold", "prediction", "correct",
                      "cosine_margin", "error_type", "reviewer", "note")


@dataclass(frozen=True)
class Run:
    path: Path
    image_ids: list           # N ids, same order as image_emb rows
    class_ids: list           # C ids, same order as the class axis of text_emb
    labels: np.ndarray        # N indices into class_ids (gold)
    image_emb: np.ndarray     # N x D, L2-normalized
    text_emb: np.ndarray      # P x C x D, L2-normalized
    templates: list           # P dicts: row, language, template_index, template, condition, prompts
    meta: dict                # model_meta.json
    extra: dict               # manifest columns beyond the required ones, e.g. {"domain": [...]}

    def template_rows(self, language):
        """Rows of text_emb for one language: 'en', 'vi' or 'vi_nodiac'."""
        rows = [t["row"] for t in self.templates if t["language"] == language]
        if not rows:
            raise KeyError(f"No templates for language {language!r}")
        return rows

    def logits(self, rows=None):
        """P' x N x C logits = logit_scale * cosine (+ logit_bias).

        Not calibrated probabilities. The bias leaves per-image softmax and argmax unchanged.
        """
        text = self.text_emb if rows is None else self.text_emb[list(rows)]
        logits = self.meta["logit_scale"] * np.einsum("nd,pcd->pnc", self.image_emb, text)
        return logits + (self.meta["logit_bias"] or 0.0)


def load_run(path):
    path = Path(path)
    status = json.loads((path / "status.json").read_text(encoding="utf-8")).get("state")
    if status != "complete":
        raise ValueError(f"Run is not complete (state={status!r}): {path}")
    meta = json.loads((path / "model_meta.json").read_text(encoding="utf-8"))
    index = json.loads((path / "text_index.json").read_text(encoding="utf-8"))
    provenance = json.loads((path / "provenance.json").read_text(encoding="utf-8"))
    image_emb = np.load(path / "image_embeddings.npy")
    text_emb = np.load(path / "text_embeddings.npy")

    image_ids, class_ids = provenance["image_order"], index["class_order"]
    if provenance["class_order"] != class_ids:
        raise ValueError("class_order differs between provenance.json and text_index.json")
    templates = index["rows"]
    if [t["row"] for t in templates] != list(range(len(templates))):
        raise ValueError("text_index rows must be numbered 0..P-1 in order")
    expected = (len(templates), len(class_ids), image_emb.shape[1] if image_emb.ndim == 2 else -1)
    if image_emb.ndim != 2 or len(image_emb) != len(image_ids) or text_emb.shape != expected:
        raise ValueError(f"Shape mismatch: images {image_emb.shape} for {len(image_ids)} ids, "
                         f"texts {text_emb.shape}, expected {expected}")
    for name, array in (("image", image_emb), ("text", text_emb)):
        norms = np.linalg.norm(array, axis=-1)
        if not np.allclose(norms, 1.0, atol=1e-3):
            raise ValueError(f"{name} embeddings are not L2-normalized")
    for key in ("logit_scale", "logit_bias"):
        if key not in meta:
            raise ValueError(f"model_meta.json lacks {key}")

    first = templates[0]["condition"]
    with (path / "predictions.csv").open(newline="", encoding="utf-8") as f:
        by_id = {r["id"]: r for r in csv.DictReader(f) if r["condition"] == first}
    if list(by_id) != image_ids:
        raise ValueError("predictions.csv image order differs from provenance image_order")
    column = {c: i for i, c in enumerate(class_ids)}
    labels = np.array([column[by_id[i]["gold"]] for i in image_ids])
    extras = [k for k in next(iter(by_id.values())) if k not in PREDICTION_COLUMNS]
    extra = {k: [by_id[i][k] for i in image_ids] for k in extras}
    return Run(path, image_ids, class_ids, labels, image_emb, text_emb, templates, meta, extra)
