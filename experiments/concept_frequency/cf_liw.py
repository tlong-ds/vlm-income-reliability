"""Let It Wag! arm of the concept-frequency pilot (design: config_liw.json).

    mapping  HF label index <-> authors' class name <-> LAION-400M counts (both estimators) <->
             published accuracy; missing and conflicting counts are flagged per estimator
    analyze  same per-class split and incremental-value test as the ImageNet arm (cf_analyze), with
             rampp0.7 as the primary estimator, plus the two cross-dataset analyses

    uv run --locked --group concept python experiments/concept_frequency/cf_liw.py mapping \
        --vlm-data "<MyDrive>/vlm-data" --out outputs/concept-frequency/liw-v1
    uv run --locked --group concept python experiments/concept_frequency/cf_liw.py analyze \
        --out outputs/concept-frequency/liw-v1 --imagenet reports/<imagenet pilot>/analysis \
        --report reports/<folder>/analysis
"""
import argparse
import glob
import hashlib
import json
import os
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from cf_analyze import (A, auroc, boot_ci, count_groups, cv_errors, incremental, ols_fit, per_class,
                        read_csv, write_csv)

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config_liw.json").read_text())
SUFFIXES = ("bird", "flowers", "aircraft", "food")
ESTIMATORS = {"rampp": "*_laion400m_rampp0.7_search_counts.json",
              "integrated": "*_laion400m_integrated_tlemmatized_i0.7_search_counts.json"}


def class_name(folder):
    parts = folder.split("_")
    return "_".join(parts[:-1]) if parts[-1] in SUFFIXES else folder


def norm(s):
    return re.sub(r"\s+", " ", s.lower().replace("_", " ")).strip()


def mapping(vlm_data, out):
    out.mkdir(parents=True, exist_ok=True)
    readme = (vlm_data / "let-it-wag" / "README.md").read_text()
    folders = [n.strip() for _, n in sorted(re.findall(r"'(\d+)': (.+)", readme), key=lambda x: int(x[0]))]
    sha = hashlib.sha256("\n".join(folders).encode()).hexdigest()
    assert sha == CONFIG["dataset"]["label_names_sha256"], "label list differs from config_liw.json"
    cf = vlm_data / "concept-frequency"
    pub = json.loads((cf / "let_it_wag_datasets" / "evaluations" / "let_it_wag_ensemble_results.json")
                     .read_text())[CONFIG["counts"]["published_key"]]["classwise"]
    index = {}
    for est, pattern in ESTIMATORS.items():
        idx = defaultdict(dict)
        for f in glob.glob(str(cf / "search_counts" / pattern)):
            src = os.path.basename(f).split("_laion400m")[0]
            for k, v in json.loads(Path(f).read_text()).items():
                idx[norm(k)][src] = int(v)
        index[est] = idx
    rows = []
    for i, folder in enumerate(folders):
        name = class_name(folder)
        row = dict(index=i, folder=folder, classname=name, published_acc=pub[name])
        for est, idx in index.items():
            hits = idx.get(norm(name), {})
            values = sorted(set(hits.values()))
            row[f"count_{est}"] = values[0] if len(values) == 1 else ""
            row[f"status_{est}"] = "ok" if len(values) == 1 else ("missing" if not values else "conflict")
            row[f"sources_{est}"] = ";".join(f"{k}={v}" for k, v in sorted(hits.items()))
        rows.append(row)
    write_csv(out / "mapping.csv", rows)
    report = {est: dict(ok=sum(r[f"status_{est}"] == "ok" for r in rows),
                        zero=sum(r[f"status_{est}"] == "ok" and r[f"count_{est}"] == 0 for r in rows),
                        conflict=[r["classname"] for r in rows if r[f"status_{est}"] == "conflict"],
                        missing=[r["classname"] for r in rows if r[f"status_{est}"] == "missing"])
              for est in ESTIMATORS}
    report.update(classes=len(rows), label_names_sha256=sha)
    (out / "mapping_report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=1))


def cross_dataset(liw, inet, count_key):
    """Pooled CV with a dataset indicator, and transfer of both models from ImageNet to Let It Wag!."""
    b = A["bootstrap"]

    def valid(rows):
        return [r for r in rows if np.isfinite(r["auroc_B"]) and np.isfinite(r["acc_A"])
                and r[count_key] != "" and r[count_key] is not None]

    liw_rows, inet_rows = valid(liw), valid(inet)
    both = inet_rows + liw_rows
    y = np.array([r["auroc_B"] for r in both], float)
    acc = np.array([r["acc_A"] for r in both], float)
    lc = np.log1p(np.array([float(r[count_key]) for r in both]))
    d = np.r_[np.zeros(len(inet_rows)), np.ones(len(liw_rows))]
    X0 = np.c_[np.ones_like(acc), acc, d]
    X1 = np.c_[X0, lc]
    e0, e1 = cv_errors([X0, X1], y, A["cv"]["folds"], A["cv"]["seed"])
    diff = e0 - e1
    lo, hi, _ = boot_ci(lambda i: diff[i].mean(), len(y), b["resamples"], b["seed"])
    pooled = dict(setting=f"pooled ImageNet + Let It Wag!, dataset indicator, {count_key}",
                  classes=len(y), mse_baseline=e0.mean(), mse_full=e1.mean(), delta_mse=diff.mean(),
                  delta_ci_low=lo, delta_ci_high=hi, beta_log1p_count=ols_fit(X1, y)[-1],
                  beta_dataset=ols_fit(X0, y)[2], baseline_bias=None)
    nI = len(inet_rows)
    Z0, Z1 = X0[:, :2], X1[:, [0, 1, 3]]
    b0, b1 = ols_fit(Z0[:nI], y[:nI]), ols_fit(Z1[:nI], y[:nI])
    t0 = (y[nI:] - Z0[nI:] @ b0) ** 2
    t1 = (y[nI:] - Z1[nI:] @ b1) ** 2
    tdiff = t0 - t1
    tlo, thi, _ = boot_ci(lambda i: tdiff[i].mean(), len(tdiff), b["resamples"], b["seed"])
    transfer = dict(setting=f"fit on ImageNet, evaluate on Let It Wag!, {count_key}",
                    classes=len(tdiff), mse_baseline=t0.mean(), mse_full=t1.mean(), delta_mse=tdiff.mean(),
                    delta_ci_low=tlo, delta_ci_high=thi, beta_log1p_count=b1[-1], beta_dataset=None,
                    baseline_bias=float(np.mean(y[nI:] - Z0[nI:] @ b0)))
    return [pooled, transfer]


def analyze(out, imagenet_dir, report_dir):
    out, report_dir = Path(out), Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    mp = read_csv(out / "mapping.csv")
    preds = read_csv(out / "predictions.csv")
    run = json.loads((out / "run.json").read_text())
    cls = per_class(preds, len(mp), CONFIG["split"]["seed"])
    for r, m in zip(cls, mp):
        r.update(classname=m["classname"], published_acc=float(m["published_acc"]) / 100,
                 count_rampp=int(m["count_rampp"]) if m["status_rampp"] == "ok" else "",
                 count_integrated=int(m["count_integrated"]) if m["status_integrated"] == "ok" else "")
    acc = np.array([r["acc"] for r in cls])
    pubacc = np.array([r["published_acc"] for r in cls])
    sanity = dict(images=len(preds), accuracy=run["accuracy"], published_full=float(pubacc.mean()),
                  classwise_mean_abs_diff=float(np.abs(acc - pubacc).mean()),
                  classwise_max_abs_diff=float(np.abs(acc - pubacc).max()),
                  classwise_pearson=float(np.corrcoef(acc, pubacc)[0, 1]),
                  classes_within_1pt=int((np.abs(acc - pubacc) < 0.01).sum()))

    primary = [r for r in cls if r["count_rampp"] != ""]
    counts = np.array([r["count_rampp"] for r in primary])
    group, cuts = count_groups(counts)
    corr_img = np.array([int(r["correct"]) for r in preds], bool)
    msp_img = np.array([float(r["msp"]) for r in preds])
    cls_img = np.array([int(r["true_class"]) for r in preds])
    b = A["bootstrap"]
    groups = []
    for g in range(4):
        members = np.array([r["index"] for r, gg in zip(primary, group) if gg == g])
        sel = np.isin(cls_img, members)
        img_by_class = {c: np.flatnonzero(cls_img == c) for c in members}

        def pooled(i, members=members, img_by_class=img_by_class):
            idx = np.concatenate([img_by_class[members[j]] for j in i])
            return auroc(msp_img[idx], corr_img[idx])

        lo, hi, valid = boot_ci(pooled, len(members), b["resamples"], b["seed"])
        within = [cls[c]["auroc_all"] for c in members if np.isfinite(cls[c]["auroc_all"])]
        groups.append(dict(group=g + 1, count_min=int(counts[group == g].min()),
                           count_max=int(counts[group == g].max()), classes=len(members),
                           images=int(sel.sum()), correct=int(corr_img[sel].sum()),
                           wrong=int((~corr_img[sel]).sum()), accuracy=float(corr_img[sel].mean()),
                           classes_both_outcomes_all=len(within),
                           classes_both_outcomes_B=int(sum(np.isfinite(cls[c]["auroc_B"]) for c in members)),
                           pooled_auroc_f=auroc(msp_img[sel], corr_img[sel]), pooled_ci_low=lo,
                           pooled_ci_high=hi,
                           mean_within_class_auroc_f=float(np.mean(within)) if within else np.nan,
                           valid_resamples=valid))

    integ = [r for r in cls if r["count_integrated"] != ""]
    inc = [incremental(primary, "acc_A", "auroc_B", "count_rampp",
                       label="primary: acc_A -> auroc_B, rampp0.7, msp"),
           incremental(primary, "acc_B", "auroc_A", "count_rampp", label="swap A/B"),
           incremental(integ, "acc_A", "auroc_B", "count_integrated", label="count estimator integrated"),
           incremental(primary, "acc_A", "auroc_B_margin", "count_rampp", label="margin score"),
           incremental(primary, "acc_A", "auroc_B", "count_rampp", extra_sq=True, label="baseline + acc_A^2")]

    both = [r for r in cls if np.isfinite(r["auroc_A"]) and np.isfinite(r["auroc_B"])]
    reliability = dict(classes=len(both),
                       pearson_auroc_A_vs_B=float(np.corrcoef([r["auroc_A"] for r in both],
                                                              [r["auroc_B"] for r in both])[0, 1]),
                       spearman_auroc_A_vs_B=float(spearmanr([r["auroc_A"] for r in both],
                                                             [r["auroc_B"] for r in both]).statistic))
    excluded = dict(count_missing_or_conflict_rampp=len(cls) - len(primary),
                    no_outcome_B=int(sum(not np.isfinite(r["auroc_B"]) for r in primary)),
                    all_correct_B=int(sum(r["wrong_B"] == 0 for r in primary)),
                    all_wrong_B=int(sum(r["correct_B"] == 0 for r in primary)))

    inet = read_csv(Path(imagenet_dir) / "01_class_table.csv")
    for r in inet:
        for k in ("acc_A", "auroc_B"):
            r[k] = float(r[k]) if r[k] not in ("", "nan") else np.nan
    cross = cross_dataset(cls, inet, "count_rampp") + cross_dataset(cls, inet, "count_integrated")
    descr = dict(imagenet_mean_acc=float(np.nanmean([float(r["acc"]) for r in inet])),
                 liw_mean_acc=float(acc.mean()),
                 imagenet_mean_auroc_B=float(np.nanmean([r["auroc_B"] for r in inet])),
                 liw_mean_auroc_B=float(np.nanmean([r["auroc_B"] for r in cls])),
                 liw_spearman_count_rampp_vs_acc=float(spearmanr(
                     [r["count_rampp"] for r in primary], [r["acc"] for r in primary]).statistic),
                 liw_spearman_acc_vs_auroc_all=float(spearmanr(
                     [r["acc"] for r in cls if np.isfinite(r["auroc_all"])],
                     [r["auroc_all"] for r in cls if np.isfinite(r["auroc_all"])]).statistic))

    def clean(rows):
        return [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()} for r in rows]

    write_csv(report_dir / "01_class_table.csv", clean(cls))
    write_csv(report_dir / "02_support_by_count_group.csv", clean(groups))
    write_csv(report_dir / "03_incremental_value.csv", clean(inc))
    write_csv(report_dir / "05_cross_dataset.csv", clean(cross))
    summary = dict(sanity=sanity, group_cuts_rampp=[int(c) for c in cuts], reliability=reliability,
                   excluded=excluded, descriptive=descr)
    (report_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=float) + "\n")
    print(json.dumps(summary, indent=1, default=float))
    for r in clean(groups) + clean(inc) + clean(cross):
        print(r)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mapping")
    m.add_argument("--vlm-data", type=Path, required=True)
    m.add_argument("--out", type=Path, required=True)
    z = sub.add_parser("analyze")
    z.add_argument("--out", type=Path, required=True)
    z.add_argument("--imagenet", type=Path, required=True)
    z.add_argument("--report", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "mapping":
        mapping(a.vlm_data, a.out)
    else:
        analyze(a.out, a.imagenet, a.report)


if __name__ == "__main__":
    main()
