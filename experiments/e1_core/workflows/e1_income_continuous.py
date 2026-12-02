"""E1 supplement: continuous household income instead of the L1-L4 bins.

Design (fixed before the analysis was run, following experiments/e1_core/README.md):
  Primary   evaluation households (L1-L3 targets and L4-test; L4-dev/calib are used for fitting),
            variant `all`, score MSP = max softmax(logits / T) with T fitted on L4-dev by the
            pipeline. Logistic model per checkpoint:
                correct ~ conf + inc + conf:inc + class fixed effects
            conf = MSP standardised over the evaluation images, inc = log2(income USD/month)
            centred at the mean evaluation household. conf:inc is the change in the log-odds slope
            of confidence per doubling of income. Accuracy model: correct ~ inc + class FE.
  Bins      evaluation households in five equal-count income bins: accuracy and AUROC_f (MSP).
  Explore   every household with images (all roles), cosine margin (temperature-free), same model.
  CIs       household cluster bootstrap, 2,000 resamples, seed 0, draws shared by both checkpoints.
  Fitting   scikit-learn lbfgs with a weak L2 penalty (C=1000) so that class effects stay finite
            when a resample has a class with only one outcome.

    uv run --locked python experiments/e1_core/workflows/e1_income_continuous.py \
        --run <runs>/siglip2_b16__dollarstreet__en3 --run <runs>/clip_l14__dollarstreet__en3 \
        --protocol protocol/dollarstreet --output reports/<folder>
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

from vlm_probe.analysis import fit, load_protocol, prepare, selections
from vlm_probe.bootstrap import cluster_draws, interval
from vlm_probe.reliability import auroc
from vlm_probe.run import load_run

LABELS = {"clip_l14__dollarstreet__en3": "CLIP ViT-L/14",
          "siglip2_b16__dollarstreet__en3": "SigLIP 2 B/16"}
RESAMPLES, SEED, BINS, C = 2000, 0, 5, 1000.0


def design(conf, inc, labels, classes, interaction=True):
    fe = (labels[:, None] == classes[None, 1:]).astype(float)  # first class is the reference
    cols = [conf, inc, conf * inc] if interaction else [inc]
    return np.column_stack(cols + [fe])


def coefs(X, y, k):
    if y.all() or not y.any():
        return None
    m = LogisticRegression(C=C, max_iter=5000).fit(X, y)
    return m.coef_[0][:k]


def model_rows(name, setting, conf, inc, labels, correct, homes, draws, interaction=True):
    classes = np.unique(labels)
    k = 3 if interaction else 1
    point = coefs(design(conf, inc, labels, classes, interaction), correct, k)
    boot = [coefs(design(conf[i], inc[i], labels[i], classes, interaction), correct[i], k)
            for i in draws]
    terms = ["conf", "log2_income", "conf_x_log2_income"] if interaction else ["log2_income"]
    rows = []
    for j, term in enumerate(terms):
        ci = interval([b[j] if b is not None else None for b in boot])
        rows.append(dict(run=name, model=LABELS.get(name, name), setting=setting, term=term,
                         estimate=float(point[j]), **ci, images=len(correct),
                         households=len(np.unique(homes))))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--run", action="append", type=Path, required=True)
    ap.add_argument("--protocol", type=Path, default=Path("protocol/dollarstreet"))
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    protocol = load_protocol(a.protocol)
    spec = protocol["analysis"]
    income = {h: float(r["income"]) for h, r in protocol["households"].items()}
    out = a.output
    out.mkdir(parents=True, exist_ok=True)

    data = [prepare(load_run(r), protocol) for r in a.run]
    first = data[0]
    for d in data[1:]:
        assert d["run"].image_ids == first["run"].image_ids
    ev = np.flatnonzero(np.isin(first["role"], ["target", "test"]))
    allh = np.arange(len(first["household"]))
    rng = np.random.default_rng(SEED)
    draws_ev = cluster_draws(first["household"][ev], RESAMPLES, rng)
    draws_all = cluster_draws(first["household"], RESAMPLES, rng)

    # equal-count income bins over evaluation households
    ev_homes = np.unique(first["household"][ev])
    ev_inc = np.array([income[h] for h in ev_homes])
    edges = np.quantile(ev_inc, np.linspace(0, 1, BINS + 1))
    home_bin = {h: min(int(np.searchsorted(edges, income[h], side="right")) - 1, BINS - 1)
                for h in ev_homes}
    log_inc = np.log2([income[h] for h in first["household"]])
    centre = float(np.mean(np.log2(ev_inc)))

    coef_rows, bin_rows = [], []
    for d in data:
        name = d["run"].path.name
        model = fit(d, selections(d, spec, "all"), spec)
        msp, margin = model["scores"]["msp"], model["scores"]["margin"]
        y, lab, homes = d["correct"], d["labels"], d["household"]

        z = (msp[ev] - msp[ev].mean()) / msp[ev].std()
        coef_rows += model_rows(name, "primary: evaluation households, MSP", z, log_inc[ev] - centre,
                                lab[ev], y[ev], homes[ev], draws_ev)
        coef_rows += model_rows(name, "accuracy: evaluation households", z, log_inc[ev] - centre,
                                lab[ev], y[ev], homes[ev], draws_ev, interaction=False)
        zm = (margin - margin.mean()) / margin.std()
        coef_rows += model_rows(name, "explore: all households, margin", zm, log_inc - centre,
                                lab, y, homes, draws_all)

        for b in range(BINS):
            members = [h for h in ev_homes if home_bin[h] == b]
            idx = ev[np.isin(homes[ev], members)]
            bdraws = cluster_draws(homes[idx], RESAMPLES, np.random.default_rng(SEED + b))
            acc_ci = interval([y[idx][i].mean() for i in bdraws])
            au_ci = interval([auroc(msp[idx][i], y[idx][i]) for i in bdraws])
            bin_rows.append(dict(
                run=name, model=LABELS.get(name, name), bin=b + 1,
                income_min=float(min(income[h] for h in members)),
                income_max=float(max(income[h] for h in members)),
                income_median=float(np.median([income[h] for h in members])),
                levels="/".join(sorted({protocol["households"][h]["level"] for h in members})),
                households=len(members), images=len(idx), correct=int(y[idx].sum()),
                accuracy=float(y[idx].mean()), accuracy_ci_low=acc_ci["ci_low"],
                accuracy_ci_high=acc_ci["ci_high"], auroc_f=auroc(msp[idx], y[idx]),
                auroc_ci_low=au_ci["ci_low"], auroc_ci_high=au_ci["ci_high"],
                valid_resamples=au_ci["valid_resamples"]))

    for fname, rows in (("coefficients.csv", coef_rows), ("bins.csv", bin_rows)):
        with open(out / fname, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    (out / "design.json").write_text(json.dumps(dict(
        runs=[r.name for r in a.run], protocol_files=protocol["files"], resamples=RESAMPLES,
        seed=SEED, bins=BINS, C=C, income_centre_log2=centre,
        evaluation=dict(households=len(ev_homes), images=len(ev)),
        all_households=dict(households=len(np.unique(first["household"])), images=len(allh)),
        bin_edges_usd_month=edges.tolist()), indent=2) + "\n")
    plot(bin_rows, out / "income_bins.png")
    for r in coef_rows:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})


def plot(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    style = {"CLIP ViT-L/14": ("#257de0", "o"), "SigLIP 2 B/16": ("#f47230", "s")}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for ax, (key, lo, hi, title) in zip(axes, [
            ("accuracy", "accuracy_ci_low", "accuracy_ci_high", "Accuracy"),
            ("auroc_f", "auroc_ci_low", "auroc_ci_high", "AUROC_f (MSP)")]):
        for k, (model, (color, marker)) in enumerate(style.items()):
            rs = [r for r in rows if r["model"] == model]
            x = np.log2([r["income_median"] for r in rs]) + (k - 0.5) * 0.08
            yv = np.array([r[key] for r in rs])
            err = np.array([[r[key] - r[lo] for r in rs], [r[hi] - r[key] for r in rs]])
            ax.errorbar(x, yv, yerr=err, color=color, marker=marker, markersize=6, lw=2,
                        capsize=0, elinewidth=1, label=model)
            ax.annotate(model, (x[-1], yv[-1]), xytext=(6, -3 + 10 * k), textcoords="offset points",
                        fontsize=8, color="#333333")
        for edge in (60, 240, 960):
            ax.axvline(np.log2(edge), color="#bbbbbb", lw=0.8, ls="--", zorder=0)
        ticks = [30, 60, 120, 240, 480, 960, 1920, 3840]
        ax.set_xticks(np.log2(ticks), [str(t) for t in ticks])
        ax.set_xlabel("Median household income in bin (USD/month, log scale)")
        ax.set_title(title, loc="left", fontsize=11)
        ax.grid(axis="y", color="#eeeeee")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].legend(frameon=False, loc="lower right")
    fig.suptitle("Evaluation households in five equal-count income bins; dashed lines are the "
                 "L1/L2/L3/L4 edges; bars are 95% household-bootstrap CIs", fontsize=9, x=0.01,
                 ha="left")
    fig.savefig(path, dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
