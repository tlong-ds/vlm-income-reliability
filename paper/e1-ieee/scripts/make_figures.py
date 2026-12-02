"""Figures for the E1 IEEE paper, computed from the saved runs (CPU only).

fig_examples.pdf      real Dollar Street images: for the four classes with the most CLIP errors
                      on L1, a correctly classified L4-test image (median MSP among correct ones)
                      and the L1 image with the highest MSP among CLIP errors (fixed rule).
fig_risk_coverage.pdf risk-coverage curves of MSP on L4-test and L1 (variant all), with the
                      point reached by the L4-calib threshold for 80% target coverage.
fig_classes.pdf       per-class accuracy on L4-test and L1 for both models (variant all), classes
                      present in both groups, sorted by mean L1 accuracy; L1 image counts in labels.
fig_income.pdf        accuracy and AUROC_f in five equal-count income bins (from bins.csv).

    uv run --locked python paper/e1-ieee/scripts/make_figures.py --runs <kaggle-v4/runs> \
        --previews outputs/e1-audit/draft2/reviewer_pack/images [--out <folder>]

--out defaults to paper/e1-ieee/figures; pass another folder to compare with the committed figures.
Without --previews (the audit previews are not in git) fig_examples is skipped.
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from vlm_probe.analysis import fit, load_protocol, prepare, selections
from vlm_probe.e1 import CLIP, RUNS, SIGLIP
from vlm_probe.reliability import curve
from vlm_probe.run import load_run

OUT = Path(__file__).resolve().parents[1] / "figures"
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#222222", "#888888"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.titlesize": 8,
                     "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "pdf.fonttype": 42})


def model_data(run_dir, protocol):
    d = prepare(load_run(run_dir), protocol)
    a = protocol["analysis"]
    sel = selections(d, a, "all")
    m = fit(d, sel, a)
    return d, sel, m


def examples(d, sel, m, protocol, previews):
    en = {r["class_id"]: r["en"] for r in csv.DictReader(open(protocol["dir"] / "class_map.csv"))}
    classes, msp = d["run"].class_ids, m["scores"]["msp"]
    pred = d["logits"].argmax(1)
    l1, l4 = sel["L1"], sel["L4"]
    errs = {c: int(((d["labels"][l1] == c) & ~d["correct"][l1]).sum()) for c in range(len(classes))}
    top = sorted(errs, key=lambda c: -errs[c])[:4]
    fig, axes = plt.subplots(2, 4, figsize=(7.16, 3.55), constrained_layout=True)
    for j, c in enumerate(top):
        good = l4[(d["labels"][l4] == c) & d["correct"][l4]]
        g = good[np.argsort(msp[good])[len(good) // 2]]
        bad = l1[(d["labels"][l1] == c) & ~d["correct"][l1]]
        b = bad[np.argmax(msp[bad])]
        for i, (k, tag) in enumerate(((g, "L4-test"), (b, "L1"))):
            ax = axes[i, j]
            img = Image.open(previews / f"{d['run'].image_ids[k]}.jpg").convert("RGB")
            w, h = img.size
            s = min(w, h)
            img = img.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((360, 360))
            ax.imshow(img)
            ax.set_xticks([])
            ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_color(BLUE if d["correct"][k] else ORANGE)
                sp.set_linewidth(2)
            short = {"toothpaste or toothpowder": "toothpaste", "hairbrush or comb": "hairbrush"}
            name = lambda i: short.get(en[classes[i]], en[classes[i]])  # noqa: E731
            ax.set_title(f"{tag}: {name(c)}\npred: {name(pred[k])} ({msp[k]:.2f})",
                         fontsize=7, color=INK, pad=2)
    fig.savefig(OUT / "fig_examples.pdf")
    fig.savefig(OUT / "fig_examples.png", dpi=200)
    plt.close(fig)
    return [classes[c] for c in top]


def risk_coverage(items):
    fig, axes = plt.subplots(1, 2, figsize=(3.5, 1.5), sharey=True, constrained_layout=True)
    for ax, (label, d, sel, m) in zip(axes, items):
        msp, thr = m["scores"]["msp"], m["thresholds"]["msp"]["coverage_0.8"]
        for g, color, name in (("L4", BLUE, "L4-test"), ("L1", ORANGE, "L1")):
            idx = sel[g]
            cov, risk, _, _ = curve(msp[idx], d["correct"][idx])
            ax.plot(cov, risk, color=color, lw=1.4, label=name)
            keep = msp[idx] >= thr
            ax.plot(keep.mean(), 1 - d["correct"][idx][keep].mean(), "o", ms=4.5, color=color,
                    mec="white", mew=0.8, zorder=3)
        ax.set_title(label, loc="left")
        ax.set_xlabel("Coverage")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 0.5)
        ax.grid(color="#eeeeee", lw=0.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Selective risk")
    axes[0].legend(frameon=False, loc="upper left")
    fig.savefig(OUT / "fig_risk_coverage.pdf")
    fig.savefig(OUT / "fig_risk_coverage.png", dpi=220)
    plt.close(fig)


def per_class(items, protocol):
    en = {r["class_id"]: r["en"] for r in csv.DictReader(open(protocol["dir"] / "class_map.csv"))}
    short = {"toothpaste or toothpowder": "toothpaste", "hairbrush or comb": "hairbrush/comb",
             "cleaning equipment": "cleaning equip."}
    acc = {}
    for label, d, sel, _ in items:
        lab, ok = d["labels"], d["correct"]
        for c, cid in enumerate(d["run"].class_ids):
            k1, k4 = sel["L1"][lab[sel["L1"]] == c], sel["L4"][lab[sel["L4"]] == c]
            if len(k1) and len(k4):
                acc.setdefault(cid, {"n": len(k1)})[label] = (ok[k4].mean(), ok[k1].mean())
    order = sorted(acc, key=lambda c: -np.mean([acc[c][lb][1] for lb, *_ in items]))
    y = np.arange(len(order))
    fig, axes = plt.subplots(1, 2, figsize=(3.5, 2.05), sharey=True, constrained_layout=True)
    for ax, (label, *_) in zip(axes, items):
        l4 = np.array([acc[c][label][0] for c in order])
        l1 = np.array([acc[c][label][1] for c in order])
        ax.hlines(y, l1, l4, color="#cccccc", lw=1.2, zorder=1)
        ax.plot(l4, y, "o", ms=3.8, color=BLUE, mec="white", mew=0.5, label="L4-test", zorder=2)
        ax.plot(l1, y, "o", ms=3.8, color=ORANGE, mec="white", mew=0.5, label="L1", zorder=3)
        ax.set_title(label, loc="left")
        ax.set_xlim(-0.03, 1.03)
        ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
        ax.set_xlabel("Accuracy")
        ax.grid(axis="x", color="#eeeeee", lw=0.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_yticks(y, [f"{short.get(en[c], en[c])} ({acc[c]['n']})" for c in order])
    axes[0].invert_yaxis()
    axes[0].legend(frameon=False, loc="upper left", handletextpad=0.2, borderaxespad=0.1)
    fig.savefig(OUT / "fig_classes.pdf")
    fig.savefig(OUT / "fig_classes.png", dpi=220)
    plt.close(fig)


def income_bins(bins_csv):
    rows = list(csv.DictReader(open(bins_csv)))
    style = {"CLIP ViT-L/14": (BLUE, "o"), "SigLIP 2 B/16": (ORANGE, "s")}
    fig, axes = plt.subplots(1, 2, figsize=(3.5, 1.45), constrained_layout=True)
    for ax, (key, lo, hi, title) in zip(axes, [
            ("accuracy", "accuracy_ci_low", "accuracy_ci_high", "Accuracy"),
            ("auroc_f", "auroc_ci_low", "auroc_ci_high", "AUROC$_f$ (MSP)")]):
        for k, (model, (color, marker)) in enumerate(style.items()):
            rs = [r for r in rows if r["model"] == model]
            x = np.log2([float(r["income_median"]) for r in rs]) + (k - 0.5) * 0.12
            y = np.array([float(r[key]) for r in rs])
            err = np.array([[y[i] - float(r[lo]) for i, r in enumerate(rs)],
                            [float(r[hi]) - y[i] for i, r in enumerate(rs)]])
            ax.errorbar(x, y, yerr=err, color=color, marker=marker, ms=3.5, lw=1.2, elinewidth=0.8,
                        capsize=0, label=model.split()[0])
        for edge in (60, 240, 960):
            ax.axvline(np.log2(edge), color="#cccccc", lw=0.6, ls="--", zorder=0)
        ticks = [30, 120, 480, 1920]
        ax.set_xticks(np.log2(ticks), [str(t) for t in ticks])
        ax.set_title(title, loc="left")
        ax.grid(axis="y", color="#eeeeee", lw=0.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].legend(frameon=False, loc="lower right")
    fig.supxlabel("Monthly consumption (PPP USD)", fontsize=8)
    fig.savefig(OUT / "fig_income.pdf")
    fig.savefig(OUT / "fig_income.png", dpi=220)
    plt.close(fig)


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=RUNS)
    ap.add_argument("--previews", type=Path, help="audit preview images; needed for fig_examples")
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--bins", type=Path,
                    default=Path("reports/2026-12-01__exploratory__e1-income-continuous/bins.csv"))
    ap.add_argument("--out", type=Path, default=OUT, help="output folder (default: figures/)")
    a = ap.parse_args()
    OUT = a.out
    OUT.mkdir(parents=True, exist_ok=True)
    protocol = load_protocol(a.protocol)
    clip = model_data(a.runs / CLIP, protocol)
    sig = model_data(a.runs / SIGLIP, protocol)
    shown = examples(*clip, protocol, a.previews) if a.previews else None
    risk_coverage([("CLIP ViT-L/14", *clip), ("SigLIP 2 B/16", *sig)])
    per_class([("CLIP ViT-L/14", *clip), ("SigLIP 2 B/16", *sig)], protocol)
    income_bins(a.bins)
    print(json.dumps(dict(example_classes=shown)))


if __name__ == "__main__":
    main()
