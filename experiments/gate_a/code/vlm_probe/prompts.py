import unicodedata

TEMPLATES = {
    "en": ["a photo of a {label}.", "a picture of a {label}.", "an image of a {label}."],
    "vi": ["ảnh chụp {label}.", "bức ảnh về {label}.", "hình ảnh của {label}."],
}


def strip_diacritics(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if unicodedata.category(c) != "Mn")


def conditions(classes):
    """Every template is also evaluated alone; all conditions share image/class order."""
    result = {}
    for lang in ("en", "vi", "vi_nodiac"):
        base = "vi" if lang == "vi_nodiac" else lang
        prompts = [[t.format(label=c[base]) for c in classes] for t in TEMPLATES[base]]
        if lang == "vi_nodiac":
            prompts = [[strip_diacritics(p) for p in group] for group in prompts]
        for i, group in enumerate(prompts):
            result[f"{lang}_t{i}"] = [group]
        result[f"{lang}_ensemble"] = prompts
    return result
