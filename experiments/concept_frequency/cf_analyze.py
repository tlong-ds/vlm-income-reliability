"""Analysis for the concept-frequency pilot (design in config.json)."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text())
A = CONFIG["analysis"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def auroc(score, correct):
    """P(score of a correct prediction > score of a wrong one), ties count 1/2; NaN if one outcome."""
    correct = np.asarray(correct, bool)
    n1, n0 = correct.sum(), (~correct).sum()
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(score)
    return (r[correct].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def count_groups(counts):
    """Near-quartiles over classes; ties stay in the lower group."""
    s = np.sort(counts)
    n = len(s)
    cuts = [s[int(n * q) - 1] for q in (0.25, 0.5, 0.75)]
    return np.searchsorted(cuts, counts, side="left"), cuts


def ols_fit(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def cv_errors(Xs, y, folds, seed):
    """Out-of-fold squared errors for each design in Xs, same folds for all designs."""
    n = len(y)
    fold = np.random.default_rng(seed).permutation(n) % folds
    errs = [np.empty(n) for _ in Xs]
    for k in range(folds):
        te, tr = fold == k, fold != k
        for X, e in zip(Xs, errs):
            e[te] = (y[te] - X[te] @ ols_fit(X[tr], y[tr])) ** 2
    return errs


def boot_ci(stat, n, resamples, seed):
    rng = np.random.default_rng(seed)
    draws = np.array([stat(rng.integers(0, n, n)) for _ in range(resamples)])
    draws = draws[np.isfinite(draws)]
    return float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975)), len(draws)


def per_class(preds, n_classes, seed):
    """Split each class's images into A/B and compute class-level quantities."""
    by_class = [[] for _ in range(n_classes)]
    for r in preds:
        by_class[int(r["true_class"])].append(r)
    rng = np.random.default_rng(seed)
    out = []
    for c, rows in enumerate(by_class):
        rows = sorted(rows, key=lambda r: r["image_id"])
        perm = rng.permutation(len(rows))
        half = len(rows) // 2
        idx = dict(A=perm[:half], B=perm[half:])
        corr = np.array([int(r["correct"]) for r in rows], bool)
        msp = np.array([float(r["msp"]) for r in rows])
        mar = np.array([float(r["margin"]) for r in rows])
        d = dict(index=c, n=len(rows), correct=int(corr.sum()), wrong=int((~corr).sum()),
                 acc=corr.mean() if len(rows) else np.nan,
                 auroc_all=auroc(msp, corr), auroc_all_margin=auroc(mar, corr))
        for s in "AB":
            i = idx[s]
            d[f"acc_{s}"] = corr[i].mean() if len(i) else np.nan
            d[f"correct_{s}"] = int(corr[i].sum())
            d[f"wrong_{s}"] = int((~corr[i]).sum())
            d[f"auroc_{s}"] = auroc(msp[i], corr[i])
            d[f"auroc_{s}_margin"] = auroc(mar[i], corr[i])
        out.append(d)
    return out


def incremental(cls, acc_key, y_key, count_key, extra_sq=False, label=""):
    rows = [r for r in cls if np.isfinite(r[y_key]) and np.isfinite(r[acc_key])]
    y = np.array([r[y_key] for r in rows])
    acc = np.array([r[acc_key] for r in rows])
    lc = np.log1p(np.array([r[count_key] for r in rows], float))
    one = np.ones_like(acc)
    X0 = np.c_[one, acc, acc ** 2] if extra_sq else np.c_[one, acc]
    X1 = np.c_[X0, lc]
    e0, e1 = cv_errors([X0, X1], y, A["cv"]["folds"], A["cv"]["seed"])
    diff = e0 - e1
    b = A["bootstrap"]
    lo, hi, valid = boot_ci(lambda i: diff[i].mean(), len(y), b["resamples"], b["seed"])
    beta = ols_fit(X1, y)[-1]
    blo, bhi, _ = boot_ci(lambda i: ols_fit(X1[i], y[i])[-1], len(y), b["resamples"], b["seed"])
    rho = spearmanr(lc, y - X0 @ ols_fit(X0, y)).statistic
    return dict(setting=label, classes=len(y), mse_baseline=e0.mean(), mse_full=e1.mean(),
                delta_mse=diff.mean(), delta_ci_low=lo, delta_ci_high=hi,
                delta_rel=diff.mean() / e0.mean(), beta_log1p_count=beta, beta_ci_low=blo,
                beta_ci_high=bhi, spearman_count_vs_baseline_residual=rho, valid_resamples=valid)


def analyze(out, report_dir=None):
    out = Path(out)
    report_dir = Path(report_dir) if report_dir else out / "analysis"
    report_dir.mkdir(parents=True, exist_ok=True)
    mapping = read_csv(out / "mapping.csv")
    preds = read_csv(out / "predictions.csv")
    run = json.loads((out / "run.json").read_text())
    C = len(mapping)
    cls = per_class(preds, C, CONFIG["split"]["seed"])
    for r, m in zip(cls, mapping):
        r.update(wnid=m["wnid"], classname=m["classname"], count_integrated=int(m["count_integrated"]),
                 count_rampp=int(m["count_rampp"]), published_acc=float(m["published_acc"]) / 100)
    counts = np.array([r["count_integrated"] for r in cls])
    group, cuts = count_groups(counts)
    for r, g in zip(cls, group):
        r["group"] = int(g)

    # sanity vs published accuracy
    acc = np.array([r["acc"] for r in cls])
    pub = np.array([r["published_acc"] for r in cls])
    sanity = dict(images=len(preds), accuracy=run["accuracy"], published_full=pub.mean(),
                  classwise_mean_abs_diff=float(np.abs(acc - pub).mean()),
                  classwise_max_abs_diff=float(np.abs(acc - pub).max()),
                  classwise_pearson=float(np.corrcoef(acc, pub)[0, 1]),
                  classes_exact=int((np.abs(acc - pub) < 1e-9).sum()))

    # descriptive support and pooled AUROC_f by count group
    corr_img = np.array([int(r["correct"]) for r in preds], bool)
    msp_img = np.array([float(r["msp"]) for r in preds])
    cls_img = np.array([int(r["true_class"]) for r in preds])
    b = A["bootstrap"]
    groups = []
    for g in range(4):
        members = np.flatnonzero(group == g)
        sel = np.isin(cls_img, members)
        img_by_class = {c: np.flatnonzero(cls_img == c) for c in members}

        def pooled(i, members=members, img_by_class=img_by_class):
            idx = np.concatenate([img_by_class[members[j]] for j in i])
            return auroc(msp_img[idx], corr_img[idx])

        lo, hi, valid = boot_ci(pooled, len(members), b["resamples"], b["seed"])
        within = [cls[c]["auroc_all"] for c in members if np.isfinite(cls[c]["auroc_all"])]
        groups.append(dict(
            group=g + 1, count_min=int(counts[members].min()), count_max=int(counts[members].max()),
            classes=len(members), images=int(sel.sum()), correct=int(corr_img[sel].sum()),
            wrong=int((~corr_img[sel]).sum()), accuracy=float(corr_img[sel].mean()),
            classes_both_outcomes_50=len(within),
            classes_both_outcomes_B=int(sum(np.isfinite(cls[c]["auroc_B"]) for c in members)),
            pooled_auroc_f=auroc(msp_img[sel], corr_img[sel]), pooled_ci_low=lo, pooled_ci_high=hi,
            mean_within_class_auroc_f=float(np.mean(within)) if within else np.nan,
            valid_resamples=valid))

    # incremental value of log1p(count) beyond class accuracy (out of sample)
    inc = [incremental(cls, "acc_A", "auroc_B", "count_integrated", label="primary: acc_A -> auroc_B, integrated, msp"),
           incremental(cls, "acc_B", "auroc_A", "count_integrated", label="swap A/B"),
           incremental(cls, "acc_A", "auroc_B", "count_rampp", label="count estimator rampp0.7"),
           incremental(cls, "acc_A", "auroc_B_margin", "count_integrated", label="margin score"),
           incremental(cls, "acc_A", "auroc_B", "count_integrated", extra_sq=True, label="baseline + acc_A^2")]

    # split-half reliability of within-class AUROC_f (how much is predictable at all)
    both = [r for r in cls if np.isfinite(r["auroc_A"]) and np.isfinite(r["auroc_B"])]
    reliability = dict(classes=len(both),
                       spearman_auroc_A_vs_B=float(spearmanr([r["auroc_A"] for r in both],
                                                             [r["auroc_B"] for r in both]).statistic),
                       pearson_auroc_A_vs_B=float(np.corrcoef([r["auroc_A"] for r in both],
                                                              [r["auroc_B"] for r in both])[0, 1]))
    excluded = [dict(group=g + 1, classes=int((group == g).sum()),
                     excluded_no_outcome_B=int(sum(1 for r in cls if r["group"] == g and not np.isfinite(r["auroc_B"]))),
                     all_correct_B=int(sum(1 for r in cls if r["group"] == g and r["wrong_B"] == 0)),
                     all_wrong_B=int(sum(1 for r in cls if r["group"] == g and r["correct_B"] == 0)))
                for g in range(4)]

    def clean(rows):
        return [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()} for r in rows]

    write_csv(report_dir / "01_class_table.csv", clean(cls))
    write_csv(report_dir / "02_support_by_count_group.csv", clean(groups))
    write_csv(report_dir / "03_incremental_value.csv", clean(inc))
    write_csv(report_dir / "04_excluded_by_group.csv", excluded)
    summary = dict(sanity=sanity, group_cuts=[int(c) for c in cuts], reliability=reliability)
    (report_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=float) + "\n")
    print(json.dumps(summary, indent=1, default=float))
    for r in clean(groups) + clean(inc):
        print(r)
