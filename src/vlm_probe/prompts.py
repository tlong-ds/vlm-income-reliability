"""Prompt templates and the 12 evaluation conditions (3 languages x (3 templates + ensemble))."""
import unicodedata

TEMPLATES = {
    "en": ["a photo of a {label}.", "a picture of a {label}.", "an image of a {label}."],
    "vi": ["ảnh chụp {label}.", "bức ảnh về {label}.", "hình ảnh của {label}."],
}
LANGUAGES = ("en", "vi", "vi_nodiac")


def strip_diacritics(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def prompt_rows(classes):
    """One row per (language, template). Row p holds one prompt per class, in class order,
    and matches row p of the text embeddings."""
    rows = []
    for lang in LANGUAGES:
        base = "vi" if lang == "vi_nodiac" else lang
        for i, template in enumerate(TEMPLATES[base]):
            prompts = [template.format(label=c[base]) for c in classes]
            if lang == "vi_nodiac":
                prompts = [strip_diacritics(p) for p in prompts]
            rows.append(dict(language=lang, template=template, condition=f"{lang}_t{i}",
                             prompts=prompts))
    return rows


def conditions(rows):
    """Condition name -> prompt rows it uses: each template alone, plus one ensemble per language."""
    result = {r["condition"]: [p] for p, r in enumerate(rows)}
    for lang in LANGUAGES:
        result[f"{lang}_ensemble"] = [p for p, r in enumerate(rows) if r["language"] == lang]
    return result
