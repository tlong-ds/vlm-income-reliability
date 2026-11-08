import unicodedata

TEMPLATES = {
    "en": ["a photo of a {label}.", "a picture of a {label}.", "an image of a {label}."],
    "vi": ["ảnh chụp {label}.", "bức ảnh về {label}.", "hình ảnh của {label}."],
}
LANGUAGES = ("en", "vi", "vi_nodiac")


def strip_diacritics(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if unicodedata.category(c) != "Mn")


def template_groups(classes):
    """One entry per (language, template), in a fixed order.

    Row p of text_embeddings.npy holds the class prompts of entry p, in class order.
    """
    groups = []
    for lang in LANGUAGES:
        base = "vi" if lang == "vi_nodiac" else lang
        for i, template in enumerate(TEMPLATES[base]):
            prompts = [template.format(label=c[base]) for c in classes]
            if lang == "vi_nodiac":
                prompts = [strip_diacritics(p) for p in prompts]
            groups.append(dict(language=lang, template_index=i, template=template,
                               condition=f"{lang}_t{i}", prompts=prompts))
    return groups


def conditions(classes):
    """Every template is also evaluated alone; all conditions share image/class order."""
    result = {}
    groups = template_groups(classes)
    for lang in LANGUAGES:
        own = [g for g in groups if g["language"] == lang]
        for g in own:
            result[g["condition"]] = [g["prompts"]]
        result[f"{lang}_ensemble"] = [g["prompts"] for g in own]
    return result
