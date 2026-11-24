"""open_clip embedding for the pilot (Colab/GPU). Heavy imports stay inside functions.

Image embeddings are cached on Drive keyed by model and by the exact file list, so a rerun or a
Colab disconnect never re-encodes. Images are read at original resolution; the model's own
transform does the (unavoidable) resize in memory only.
"""

import hashlib
import time
from pathlib import Path

import numpy as np

from .prompts import TEMPLATES, strip_diacritics

# (open_clip name, pretrained tag, multilingual). Pilot default is the first entry only.
MODELS = {
    "siglip2-b16": ("ViT-B-16-SigLIP2", "webli", True),
    "siglip-i18n-b16": ("ViT-B-16-SigLIP-i18n-256", "webli", True),
    "nllb-siglip-large": ("nllb-clip-large-siglip", "v1", True),
    "mclip2-h14": ("ViT-H-14-worldwide", "metaclip2_worldwide", True),
    # English-only sanity check from the proposal (vi labels are near chance on it)
    "clip-l14": ("ViT-L-14", "openai", False),
}

# condition -> (templates language, class-name column in the labels CSV, NLLB language code)
CONDITIONS = {
    "en/en": ("en", "en", "eng_Latn"),
    "vi/vi": ("vi", "vi", "vie_Latn"),
    "en/vi": ("en", "vi", "vie_Latn"),
    "vi/en": ("vi", "en", "vie_Latn"),
    "vi/vi_nodiac": ("vi_nodiac", "vi", "vie_Latn"),
    "vi/vi_clf": ("vi", "vi_classifier", "vie_Latn"),
}


def load(model_key, device):
    import open_clip

    name, tag, _ = MODELS[model_key]
    model, _, transform = open_clip.create_model_and_transforms(name, pretrained=tag, device=device)
    return model.eval(), transform, open_clip.get_tokenizer(name)


def files_digest(files):
    return hashlib.sha256("\n".join(files).encode()).hexdigest()[:16]


def encode_images(model, transform, paths, device, batch_size=64, workers=8):
    import torch
    from PIL import Image
    from torch.utils.data import DataLoader, Dataset

    class Images(Dataset):
        def __len__(self):
            return len(paths)

        def __getitem__(self, i):
            with Image.open(paths[i]) as im:
                return transform(im.convert("RGB"))

    out, t0 = [], time.time()
    with torch.no_grad(), torch.autocast(device, enabled=device == "cuda"):
        for k, xb in enumerate(DataLoader(Images(), batch_size=batch_size, num_workers=workers)):
            z = model.encode_image(xb.to(device)).float()
            out.append(torch.nn.functional.normalize(z, dim=-1).cpu())
            if k % 20 == 0:
                print(f"  images {min((k + 1) * batch_size, len(paths))}/{len(paths)} "
                      f"({time.time() - t0:.0f}s)", flush=True)
    return torch.cat(out).numpy()


def _from_superset(model_key, files, cache_dir):
    """Rows for `files` out of any cached run (same model) that already holds all of them."""
    want = [str(f) for f in files]
    for path in sorted(Path(cache_dir).glob(f"{model_key}_*.npz")):
        z = np.load(path)
        have = {f: i for i, f in enumerate(z["files"].astype(str))}
        if all(f in have for f in want):
            return z["emb"][[have[f] for f in want]]
    return None


def cached_image_embeddings(model_key, files, root, cache_dir, device, **kw):
    cache = Path(cache_dir) / f"{model_key}_{files_digest(files)}.npz"
    if cache.exists():
        return np.load(cache)["emb"]
    sub = _from_superset(model_key, files, cache_dir)
    if sub is not None:
        return sub
    model, transform, _ = load(model_key, device)
    emb = encode_images(model, transform, [str(Path(root) / f) for f in files], device, **kw)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, emb=emb, files=np.array(files))
    return emb


def text_prototypes(model_key, labels, conditions, device):
    """{cond: (C, d)} mean of per-template normalised text embeddings, renormalised.

    Also returns the model's logit scale (exp). labels: list of dicts in class order.
    """
    import torch

    model, _, tok = load(model_key, device)
    protos = {}
    for cond in conditions:
        tpl_key, col, lang = CONDITIONS[cond]
        base = "vi" if tpl_key == "vi_nodiac" else tpl_key
        names = [r[col] for r in labels]
        templates = TEMPLATES[base]
        if tpl_key == "vi_nodiac":
            templates, names = [strip_diacritics(t) for t in templates], \
                [strip_diacritics(n) for n in names]
        if hasattr(tok, "set_language"):
            tok.set_language(lang)
        with torch.no_grad():
            per = [torch.nn.functional.normalize(
                model.encode_text(tok([t.format(label=n) for n in names]).to(device)).float(),
                dim=-1) for t in templates]
        p = torch.nn.functional.normalize(torch.stack(per).mean(0), dim=-1)
        protos[cond] = p.cpu().numpy()
    return protos, float(model.logit_scale.exp().item())
