"""Build demo/index.html: an offline page to explore threshold transfer on the released E1 runs.

The page carries, for each model, the MSP and correctness of every L4-calib photo (to pick the
threshold, as the paper does) and of every evaluation photo (L4-test, L3, L2, L1), plus small
thumbnails of the example photos. It recomputes thresholds, coverage and selective risk in the
browser with the same rules as src/vlm_probe/reliability.py; the default rule reproduces Table II.
No model runs: everything comes from the saved logits, as in `vlm-probe analyze` (variant all).

    uv run --locked python demo/build_demo.py --previews outputs/e1-audit/draft2/reviewer_pack/images

The previews are the audit images (not in git); only the thumbnails written into the page are.
"""
import argparse
import base64
import csv
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from vlm_probe.analysis import fit, load_protocol, prepare, selections
from vlm_probe.e1 import CLIP, RUNS, SIGLIP

HERE = Path(__file__).resolve().parent
GROUPS = ("L4", "L3", "L2", "L1")  # selection keys; "L4" is L4-test
N_PAIRS, N_EXTRA = 4, 8


def model_data(run_dir, protocol):
    from vlm_probe.run import load_run
    d = prepare(load_run(run_dir), protocol)
    a = protocol["analysis"]
    sel = selections(d, a, "all")
    m = fit(d, sel, a)
    return d, sel, m


def examples(d, sel, msp):
    """Image indices: the paper's Fig. 1 pairs (CLIP rule) and CLIP's most confident other L1 errors."""
    y, ok = d["labels"], d["correct"]
    l1, l4 = sel["L1"], sel["L4"]
    errs = {c: int(((y[l1] == c) & ~ok[l1]).sum()) for c in set(y[l1])}
    top = sorted(errs, key=lambda c: (-errs[c], c))[:N_PAIRS]
    picked = []
    for c in top:
        good = l4[(y[l4] == c) & ok[l4]]
        bad = l1[(y[l1] == c) & ~ok[l1]]
        picked += [int(good[np.argsort(msp[good])[len(good) // 2]]), int(bad[np.argmax(msp[bad])])]
    wrong = l1[~ok[l1]]
    extra = [int(i) for i in wrong[np.argsort(-msp[wrong])] if int(i) not in picked][:N_EXTRA]
    return picked, extra


def thumbnail(path, size=240):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = min(w, h)
    img = img.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((size, size))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--previews", type=Path, required=True, help="audit preview images")
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--out", type=Path, default=HERE / "index.html")
    a = ap.parse_args()
    protocol = load_protocol(a.protocol)
    with open(protocol["dir"] / "class_map.csv", newline="", encoding="utf-8") as f:
        names = {r["class_id"]: r["en"] for r in csv.DictReader(f)}

    data = {"models": {}, "examples": []}
    loaded = {}
    for key, label, run in (("clip", "CLIP ViT-L/14", CLIP), ("siglip2", "SigLIP 2 B/16", SIGLIP)):
        d, sel, m = model_data(a.runs / run, protocol)
        msp = m["scores"]["msp"]
        loaded[key] = (d, sel, msp)
        group = {g: sel[g] for g in GROUPS}
        data["models"][key] = {
            "label": label,
            "temperature": m["temperature"],
            "paper_thresholds": m["thresholds"]["msp"],
            "calib": {"msp": msp[sel["calib"]].tolist(), "correct": d["correct"][sel["calib"]].astype(int).tolist()},
            "groups": {g: {"msp": msp[idx].tolist(), "correct": d["correct"][idx].astype(int).tolist()}
                       for g, idx in group.items()},
        }

    d, sel, msp = loaded["clip"]
    pairs, extra = examples(d, sel, msp)
    ids = d["run"].image_ids
    for kind, chosen in (("pair", pairs), ("extra", extra)):
        for i in chosen:
            image_id = ids[i]
            card = {"kind": kind, "id": image_id, "group": "L1" if i in set(sel["L1"].tolist()) else "L4-test",
                    "truth": names[d["run"].class_ids[d["labels"][i]]],
                    "image": thumbnail(a.previews / f"{image_id}.jpg"), "models": {}}
            for key, (dm, _, mm) in loaded.items():
                j = list(dm["run"].image_ids).index(image_id)
                card["models"][key] = {"pred": names[dm["run"].class_ids[int(dm["logits"][j].argmax())]],
                                       "msp": float(mm[j]), "correct": bool(dm["correct"][j])}
            data["examples"].append(card)

    page = (HERE / "template.html").read_text(encoding="utf-8")
    a.out.write_text(page.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))), encoding="utf-8")
    print(f"wrote {a.out} ({a.out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
