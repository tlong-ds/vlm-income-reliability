"""Prompt pools and evaluation conditions.

A pool maps language -> templates; `strip_diacritics` derives extra languages (vi_nodiac) from a
base language. A run encodes one row per (language, template); each language also gets an
ensemble condition (mean template embedding, renormalized).
"""
import json
import unicodedata
from pathlib import Path

DEFAULT_POOL = {
    "templates": {
        "en": ["a photo of a {label}.", "a picture of a {label}.", "an image of a {label}."],
        "vi": ["ảnh chụp {label}.", "bức ảnh về {label}.", "hình ảnh của {label}."],
    },
    "strip_diacritics": {"vi_nodiac": "vi"},
}


def strip_diacritics(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def load_pool(path=None):
    """Pool from a JSON file (e.g. protocol/prompts/*.json); None gives DEFAULT_POOL."""
    if path is None:
        return DEFAULT_POOL
    pool = json.loads(Path(path).read_text(encoding="utf-8"))
    templates = pool.get("templates")
    if not templates or any(not t or any("{label}" not in x for x in t)
                            for t in templates.values()):
        raise ValueError("Pool needs templates: {language: [... '{label}' ...]}")
    if any(base not in templates for base in pool.get("strip_diacritics", {}).values()):
        raise ValueError("strip_diacritics must derive from a language in templates")
    return pool


def prompt_rows(classes, pool=DEFAULT_POOL):
    """One row per (language, template). Row p holds one prompt per class, in class order,
    and matches row p of the text embeddings."""
    derived = pool.get("strip_diacritics", {})
    rows = []
    for lang in [*pool["templates"], *derived]:
        base = derived.get(lang, lang)
        missing = [c["id"] for c in classes if not str(c.get(base, "")).strip()]
        if missing:
            raise ValueError(f"Classes lack '{base}' names needed by the prompt pool: {missing[:5]}")
        for i, template in enumerate(pool["templates"][base]):
            prompts = [template.format(label=c[base]) for c in classes]
            if lang in derived:
                prompts = [strip_diacritics(p) for p in prompts]
            rows.append(dict(language=lang, template=template, condition=f"{lang}_t{i}",
                             prompts=prompts))
    return rows


def conditions(rows):
    """Condition name -> prompt rows it uses: each template alone, plus one ensemble per language."""
    result = {r["condition"]: [p] for p, r in enumerate(rows)}
    for lang in dict.fromkeys(r["language"] for r in rows):
        result[f"{lang}_ensemble"] = [p for p, r in enumerate(rows) if r["language"] == lang]
    return result
