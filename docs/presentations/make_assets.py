"""Example photos for the slides, chosen by the rule of the paper's Fig. 1 (CLIP ViT-L/14, variant all).

For each class: the correctly classified L4-test photo with the median MSP among correct ones, and the
L1 photo with the highest MSP among CLIP errors. Writes figures/<group>_<class>.jpg and prints the
prediction and MSP of each photo for the slide captions.

    uv run --locked python docs/presentations/make_assets.py \
        --previews outputs/e1-audit/draft2/reviewer_pack/images
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from vlm_probe.analysis import fit, load_protocol, prepare, selections
from vlm_probe.e1 import CLIP, RUNS
from vlm_probe.run import load_run

OUT = Path(__file__).resolve().parent / "figures"
CLASSES = ("light_fixture", "spices")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--previews", type=Path, required=True)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    a = ap.parse_args()
    protocol = load_protocol(a.protocol)
    d = prepare(load_run(a.runs / CLIP), protocol)
    sel = selections(d, protocol["analysis"], "all")
    msp = fit(d, sel, protocol["analysis"])["scores"]["msp"]
    classes, pred = list(d["run"].class_ids), d["logits"].argmax(1)
    l1, l4 = sel["L1"], sel["L4"]
    OUT.mkdir(exist_ok=True)
    shown = {}
    for name in CLASSES:
        c = classes.index(name)
        good = l4[(d["labels"][l4] == c) & d["correct"][l4]]
        bad = l1[(d["labels"][l1] == c) & ~d["correct"][l1]]
        for tag, k in (("l4", good[np.argsort(msp[good])[len(good) // 2]]), ("l1", bad[np.argmax(msp[bad])])):
            img = Image.open(a.previews / f"{d['run'].image_ids[k]}.jpg").convert("RGB")
            w, h = img.size
            s = min(w, h)
            img = img.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((min(s, 600),) * 2)
            img.save(OUT / f"{tag}_{name}.jpg", quality=90)
            shown[f"{tag}_{name}"] = {"pred": classes[pred[k]], "msp": round(float(msp[k]), 2)}
    print(json.dumps(shown, indent=1))


if __name__ == "__main__":
    main()
