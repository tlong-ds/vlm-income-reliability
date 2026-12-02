"""Proxy analysis: the incremental-value test on the E1 checkpoints with LAION-400M counts as a proxy
(design: config_proxy.json).

For each dataset (ImageNet val, Let It Wag!) and checkpoint (OpenAI CLIP ViT-L/14, SigLIP 2 B/16), the
same per-class A/B split and models as the pilot arm of that dataset are used; the OpenCLIP LAION-400M
arm is added for comparison from its saved predictions.

    uv run --locked --group concept python experiments/concept_frequency/cf_proxy.py \
        --imagenet outputs/concept-frequency/proxy-imagenet --imagenet-mapping outputs/concept-frequency/pilot-v1/mapping.csv \
        --imagenet-openclip outputs/concept-frequency/pilot-v1/predictions.csv \
        --liw outputs/concept-frequency/proxy-liw --liw-mapping outputs/concept-frequency/liw-v1/mapping.csv \
        --liw-openclip outputs/concept-frequency/liw-v1/predictions.csv --report reports/<folder>/analysis
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from cf_analyze import incremental, per_class, read_csv, write_csv

MODELS = {"openclip_b32_laion400m": "OpenCLIP ViT-B/32 (LAION-400M, counts match)",
          "clip_l14": "OpenAI CLIP ViT-L/14 (WIT, proxy counts)",
          "siglip2_b16": "SigLIP 2 B/16 (WebLI, proxy counts; prompts as frozen config)",
          "siglip2_b16_canon": "SigLIP 2 B/16 (WebLI, proxy counts; official SigLIP text canonicalization)"}


def counts(mapping, dataset):
    """class index -> {estimator: count or None} from a pilot mapping.csv."""
    out = []
    for m in mapping:
        if dataset == "imagenet":
            out.append(dict(integrated=int(m["count_integrated"]), rampp=int(m["count_rampp"])))
        else:
            out.append({e: int(m[f"count_{e}"]) if m[f"status_{e}"] == "ok" else None
                        for e in ("integrated", "rampp")})
    return out


def analyze_one(preds, cnt, primary, other, label):
    cls = per_class(preds, len(cnt), 0)
    for r, c in zip(cls, cnt):
        r["count_primary"], r["count_other"] = c[primary], c[other]
    prim = [r for r in cls if r["count_primary"] is not None]
    oth = [r for r in cls if r["count_other"] is not None]
    rows = [incremental(prim, "acc_A", "auroc_B", "count_primary", label=f"{label} | primary {primary}"),
            incremental(prim, "acc_B", "auroc_A", "count_primary", label=f"{label} | swap A/B"),
            incremental(oth, "acc_A", "auroc_B", "count_other", label=f"{label} | estimator {other}"),
            incremental(prim, "acc_A", "auroc_B_margin", "count_primary", label=f"{label} | margin score"),
            incremental(prim, "acc_A", "auroc_B", "count_primary", extra_sq=True,
                        label=f"{label} | baseline + acc_A^2")]
    both = [r for r in cls if np.isfinite(r["auroc_A"]) and np.isfinite(r["auroc_B"])]
    acc = np.array([r["acc"] for r in cls])
    lc = [np.log1p(r["count_primary"]) for r in prim]
    summary = dict(images=len(preds), accuracy=float(np.mean([int(p["correct"]) for p in preds])),
                   classes_usable=rows[0]["classes"],
                   split_half_reliability=float(np.corrcoef([r["auroc_A"] for r in both],
                                                            [r["auroc_B"] for r in both])[0, 1]),
                   spearman_count_vs_acc=float(spearmanr(lc, [r["acc"] for r in prim]).statistic),
                   mean_acc=float(acc.mean()))
    return cls, rows, summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    for d in ("imagenet", "liw"):
        ap.add_argument(f"--{d}", type=Path, required=True)
        ap.add_argument(f"--{d}-mapping", type=Path, required=True)
        ap.add_argument(f"--{d}-openclip", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    a = ap.parse_args()
    a.report.mkdir(parents=True, exist_ok=True)
    rows, summaries = [], {}
    setups = [("imagenet", a.imagenet, a.imagenet_mapping, a.imagenet_openclip, "integrated", "rampp"),
              ("let-it-wag", a.liw, a.liw_mapping, a.liw_openclip, "rampp", "integrated")]
    for dataset, folder, mapping, openclip, primary, other in setups:
        cnt = counts(read_csv(mapping), dataset)
        for model in MODELS:
            path = openclip if model == "openclip_b32_laion400m" else folder / f"predictions_{model}.csv"
            preds = read_csv(path)
            label = f"{dataset} | {model}"
            cls, inc, summary = analyze_one(preds, cnt, primary, other, label)
            for r in inc:
                r.update(dataset=dataset, model=model)
            rows += inc
            summaries[label] = summary
            write_csv(a.report / f"classes_{dataset}_{model}.csv",
                      [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()} for r in cls])
    write_csv(a.report / "incremental_value.csv",
              [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    (a.report / "summary.json").write_text(json.dumps(summaries, indent=2, default=float) + "\n")
    print(json.dumps(summaries, indent=1, default=float))
    for r in rows:
        print(f"{r['setting']:<58} n={r['classes']:4d} dMSE={r['delta_mse']:+.6f} "
              f"[{r['delta_ci_low']:+.6f}, {r['delta_ci_high']:+.6f}] beta={r['beta_log1p_count']:+.4f}")


if __name__ == "__main__":
    main()
