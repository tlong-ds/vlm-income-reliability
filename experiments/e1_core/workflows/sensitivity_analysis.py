import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from scipy.stats import rankdata

from vlm_probe import e1

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(__file__).resolve().parents[3]
EXPORT = REPO_ROOT / e1.EXPORT
DEFAULT_OUT = REPO_ROOT / "reports" / "2026-11-30__exploratory__e1-rq3" / "analysis"
# Inputs default to the repository layout (Kaggle v4 export under outputs/, metadata under data/raw/).
# --data-dir keeps the older flat layout: one folder with every input file, protocol/ and both runs.
ap = argparse.ArgumentParser(
    description="E1 RQ3: cohort reconciliation and AUROC_f sensitivity tables."
)
ap.add_argument(
    "--data-dir", type=Path, help="flat folder holding every input below; sets their defaults"
)
ap.add_argument(
    "--analysis-dir",
    type=Path,
    help="groups.csv, gaps.csv, exclusions.csv, fit.json of the paired analysis",
)
ap.add_argument(
    "--export-dir", type=Path, help="cohort_flow.json and duplicate_content.csv of the run export"
)
ap.add_argument("--metadata", type=Path, help="Dollar Street images_v2.csv")
ap.add_argument("--protocol", type=Path, help="protocol folder (households.csv, class_map.csv)")
ap.add_argument("--cohort-pre-dedup", type=Path, help="cohort_pre_dedup.csv")
ap.add_argument("--clip-run", type=Path)
ap.add_argument("--siglip-run", type=Path)
ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
ARGS = ap.parse_args()


def pick(value, flat_name, default):
    if value is None:
        value = ARGS.data_dir / flat_name if ARGS.data_dir else default
    return value.resolve()


AN = pick(ARGS.analysis_dir, ".", EXPORT / "analysis" / "paired-clip-siglip2")
EX = pick(ARGS.export_dir, ".", EXPORT)
META = pick(
    ARGS.metadata, "images_v2.csv", REPO_ROOT / "data" / "raw" / "dollarstreet" / "images_v2.csv"
)
PROTO = pick(ARGS.protocol, "protocol/dollarstreet", REPO_ROOT / "protocol" / "dollarstreet")
PRE = pick(ARGS.cohort_pre_dedup, "cohort_pre_dedup.csv", EXPORT / "cohort_pre_dedup.csv")
CLIP = pick(
    ARGS.clip_run, e1.CLIP, EXPORT / "runs" / e1.CLIP
)
SIGLIP = pick(
    ARGS.siglip_run,
    e1.SIGLIP,
    EXPORT / "runs" / e1.SIGLIP,
)
OUT = ARGS.out_dir.resolve()
OUT.mkdir(parents=True, exist_ok=True)
RUNDIR = {p.name: str(p) for p in (CLIP, SIGLIP)}
FAMILY = {n: ("clip" if "clip" in n else "siglip") for n in RUNDIR}
SHORT = {n: ("CLIP ViT-L/14" if FAMILY[n] == "clip" else "SigLIP 2 B/16") for n in RUNDIR}
RUNS = RUNDIR


def households():
    return pd.read_csv(PROTO / "households.csv")


def add_group(df, h=None):
    """Attach level/role from protocol/dollarstreet/households.csv; grp: L1,L2,L3,dev,calib,L4-test."""
    h = households() if h is None else h
    df = df.merge(h[["household", "level", "role"]], on="household", how="left")
    assert df.level.notna().all()
    df["grp"] = np.where(
        df.level == "L4", df.role.map({"dev": "dev", "calib": "calib", "test": "L4-test"}), df.level
    )
    return df


def load(run):
    rd = RUNDIR[run]
    d = json.load(open(os.path.join(rd, "run.json")))
    img = pd.DataFrame(d["images"])
    img["income"] = img.income.astype(float)
    img["multi_topic"] = img.multi_topic.astype(int)
    p = np.load(os.path.join(rd, "embeddings.npz"))
    pr = pd.read_csv(os.path.join(rd, "predictions.csv"))
    e = pr[pr.condition == "en_ensemble"].reset_index(drop=True)
    assert e.id.tolist() == img.id.tolist()
    img["correct"] = e.correct.values.astype(int)
    img["pred"] = e.prediction.values
    return d, add_group(img), p, pr


def auroc(pos_score, neg_score):
    s = np.concatenate([pos_score, neg_score])
    r = rankdata(s)
    n1, n0 = len(pos_score), len(neg_score)
    return (r[:n1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


groups = pd.read_csv(AN / "groups.csv")
gaps = pd.read_csv(AN / "gaps.csv")
excl = pd.read_csv(AN / "exclusions.csv")
fit = json.load(open(AN / "fit.json"))  # temperature T fitted on L4-dev, per run and variant
dup = pd.read_csv(EX / "duplicate_content.csv")
meta = pd.read_csv(META)
cm = pd.read_csv(PROTO / "class_map.csv")
h = households()
cf = json.load(open(EX / "cohort_flow.json"))
MIN = 2  # protocol.json: class_control.min_per_outcome

# ---- A. Cohort before deduplication: check cohort_pre_dedup.csv against images_v2.csv + class_map.csv (type=image, >=1 topic keep=1) ----
keep = cm[cm.keep == 1].set_index("topic").class_id.to_dict()


def classes(t):
    out = []
    for x in str(t).split(","):
        x = x.strip()
        if x in keep and keep[x] not in out:
            out.append(keep[x])
    return out


m = meta[meta.type == "image"].copy()
m["cls"] = m.topics.map(classes)
m = m[m.cls.map(len) > 0].copy()
m["label"] = m.cls.str[0]
m["multi"] = (m.cls.map(len) > 1).astype(int)
m["household"] = m.place
m = add_group(m, h)
assert len(m) == cf["selected_ids"] == 5210 and m.household.nunique() == 396 and m.id.is_unique
shared_pre = len(set(m[m.grp == "L1"].label) & set(m[m.grp == "L4-test"].label))
assert shared_pre == 15 and m.multi.sum() == 72
d0, img0, _, _ = load([n for n in RUNS if FAMILY[n] == "clip"][0])
assert (
    set(img0.id) <= set(m.id)
    and (img0.set_index("id").label == m.set_index("id").label.reindex(img0.id)).all()
)  # labels match run.json
conf = dup[dup.reason == "conflicting_metadata"]
dd = dup[dup.reason == "duplicate"]
assert (
    len(dup) == cf["excluded_ids"] == 39
    and len(conf) == cf["conflicting_ids"] == 27
    and len(dd) == 12
    and len(img0) == cf["retained_ids"] == 5171
)
assert (
    not set(dup.id) & set(img0.id) and set(dd.kept_id) <= set(img0.id) and set(dup.id) <= set(m.id)
)
dm = dup.merge(m[["id", "grp", "multi"]], on="id")
pairs = Counter(" / ".join(sorted(set(x.label))) for _, x in conf.groupby("sha256"))
rec = [
    ("initial_ids_selected", len(m)),
    ("households", m.household.nunique()),
    ("multi_topic_images_pre_dedup", int(m.multi.sum())),
    ("shared_classes_L1_L4_test_pre_dedup", shared_pre),
    ("retained_images", len(img0)),
    ("excluded_ids", len(dup)),
    ("duplicate_ids_removed_same_household_label", len(dd)),
    ("duplicate_groups", dd.kept_id.nunique()),
    ("conflicting_ids_removed", len(conf)),
    ("conflicting_sha256_groups", conf.sha256.nunique()),
    ("households_with_conflicts", conf.household.nunique()),
    ("conflicting_label_pairs", ", ".join(f"{k} ({v})" for k, v in sorted(pairs.items()))),
    ("multi_topic_images_among_excluded_ids", int(dm.multi.sum())),
    ("multi_topic_images_retained", int(img0.multi_topic.sum())),
]
pd.DataFrame(rec, columns=["metric", "value"]).to_csv(
    f"{OUT}/01_cohort_reconciliation.csv", index=False
)
order = ["L1", "L2", "L3", "dev", "calib", "L4-test"]
pre = m.groupby("grp").agg(
    images_pre=("id", "size"), households=("household", "nunique"), multi_pre=("multi", "sum")
)
ref = (
    pd.read_csv(PRE).set_index("group").rename(index={"L4-calib": "calib", "L4-dev": "dev"})
)  # file written by vlm-probe dollarstreet-dedup
cls_pre = m.groupby("grp").label.nunique()
for g in order:
    assert (
        ref.loc[g, "images"],
        ref.loc[g, "households"],
        ref.loc[g, "classes"],
        ref.loc[g, "multi_topic"],
    ) == (
        pre.loc[g, "images_pre"],
        pre.loc[g, "households"],
        cls_pre[g],
        pre.loc[g, "multi_pre"],
    ), g
print("cohort_pre_dedup.csv matches the table computed from images_v2.csv + class_map.csv")
rm = dm.groupby("grp").agg(
    removed_total=("id", "size"),
    removed_duplicate=("reason", lambda s: (s == "duplicate").sum()),
    removed_conflict=("reason", lambda s: (s == "conflicting_metadata").sum()),
)
post = img0.groupby("grp").agg(
    images_post=("id", "size"),
    multi_post=("multi_topic", "sum"),
    households_post=("household", "nunique"),
    classes_post=("label", "nunique"),
)
t2 = (
    pre.join(rm)
    .join(post)
    .fillna(0)
    .astype(int)
    .reindex(order)
    .reset_index()
    .rename(columns={"grp": "group", "households": "households_pre"})
)
assert (t2.images_pre - t2.removed_total == t2.images_post).all() and (
    t2.households_pre == t2.households_post
).all()
t2.to_csv(f"{OUT}/02_dedup_by_group.csv", index=False)

# ---- B. Composition tables (groups.csv), checked against the rebuilt data ----
comp = groups.copy()
assert (comp.images - comp.correct == comp.wrong).all()
wide = comp.pivot_table(
    index=["run", "group"],
    columns="variant",
    values=["images", "households", "classes", "correct", "wrong"],
    aggfunc="first",
)
wide.columns = [f"{a}_{b}" for a, b in wide.columns]
wide = wide.reset_index()
wide["group"] = wide.group.replace({"L4": "L4-test"})
wide["o"] = wide.group.map({g: i for i, g in enumerate(order)})
wide = wide.sort_values(["run", "o"]).drop(columns="o")
wide["excluded_metadata_images"] = wide.images_all - wide.images_audited
wide["excluded_share"] = (wide.excluded_metadata_images / wide.images_all).round(4)
wide["households_lost"] = wide.households_all - wide.households_audited
wide["classes_lost"] = wide.classes_all - wide.classes_audited
for run in RUNS:  # groups.csv must match images/households/classes/correct recomputed from run.json + households.csv
    d, im, _, _ = load(run)
    for var, x in [("all", im), ("audited", im[im.multi_topic == 0])]:
        t = x.groupby("grp").agg(
            hh=("household", "nunique"),
            n=("id", "size"),
            c=("correct", "sum"),
            k=("label", "nunique"),
        )
        r = wide[wide.run == run].set_index("group")
        for g in order:
            assert (t.loc[g, "hh"], t.loc[g, "n"], t.loc[g, "c"], t.loc[g, "k"]) == (
                r.loc[g, f"households_{var}"],
                r.loc[g, f"images_{var}"],
                r.loc[g, f"correct_{var}"],
                r.loc[g, f"classes_{var}"],
            ), (run, var, g)
wide["run"] = wide.run.map(SHORT)
cols = [
    "run",
    "group",
    "households_all",
    "images_all",
    "classes_all",
    "excluded_metadata_images",
    "excluded_share",
    "households_audited",
    "images_audited",
    "classes_audited",
    "correct_all",
    "wrong_all",
    "correct_audited",
    "wrong_audited",
    "households_lost",
    "classes_lost",
]
wide[cols].to_csv(f"{OUT}/03_composition_by_group.csv", index=False)
c1 = wide[wide.run == [SHORT[n] for n in RUNS if FAMILY[n] == "clip"][0]].copy()
c1["level"] = c1.group.replace({"L4-test": "L4", "dev": "L4", "calib": "L4"})
cx = excl.merge(
    c1.groupby("level")
    .agg(images=("images_all", "sum"), excl=("excluded_metadata_images", "sum"))
    .reset_index(),
    on="level",
    suffixes=("", "_c"),
)
assert (
    (cx.images == cx.images_c).all()
    and (cx.excluded == cx.excl).all()
    and (excl.label_audit == 0).all()
)

# ---- C. AUROC_f sensitivity tables ----
a = gaps[(gaps.score == "msp") & (gaps.metric == "auroc_f")].copy()
a["run"] = a.run.map(SHORT)
a["ci_excludes_0"] = (a.ci_high < 0) | (a.ci_low > 0)
a["ci_width"] = a.ci_high - a.ci_low
ordr = {
    ("all", "pooled"): 0,
    ("audited", "pooled"): 1,
    ("audited", "common_classes"): 2,
    ("audited", "class_standardized"): 3,
}
a["o"] = [ordr[(v, n)] for v, n in zip(a.variant, a.analysis)]
a = a.sort_values(["target", "run", "o"])
cols = [
    "run",
    "target",
    "source",
    "variant",
    "analysis",
    "target_value",
    "source_value",
    "delta",
    "ci_low",
    "ci_high",
    "ci_width",
    "ci_excludes_0",
    "classes",
    "valid_resamples",
]
a[cols].round(4).to_csv(f"{OUT}/04_sensitivity_auroc_f_all_targets.csv", index=False)
a1 = a[a.target == "L1"]
a1[cols].round(4).to_csv(f"{OUT}/04_sensitivity_auroc_f_L1.csv", index=False)
sh = []
for r, x in a1.groupby("run"):
    x = x.set_index(["variant", "analysis"])
    sh.append(
        dict(
            run=r,
            L1_all=x.loc[("all", "pooled"), "target_value"],
            L1_audited=x.loc[("audited", "pooled"), "target_value"],
            L4test_all=x.loc[("all", "pooled"), "source_value"],
            L4test_audited=x.loc[("audited", "pooled"), "source_value"],
            gap_all=x.loc[("all", "pooled"), "delta"],
            gap_audited=x.loc[("audited", "pooled"), "delta"],
            gap_common=x.loc[("audited", "common_classes"), "delta"],
            gap_class_std=x.loc[("audited", "class_standardized"), "delta"],
        )
    )
sh = pd.DataFrame(sh)
sh["d_L1_filter"] = sh.L1_audited - sh.L1_all
sh["d_L4test_filter"] = sh.L4test_audited - sh.L4test_all
sh["d_gap_filter"] = sh.gap_audited - sh.gap_all
sh["d_gap_common_vs_pooled"] = sh.gap_common - sh.gap_audited
sh.round(4).to_csv(f"{OUT}/05_filter_effect.csv", index=False)

# ---- D. Support per class: L1 and L4-test, class control (>=2 correct and >=2 wrong in both groups) ----
rows = []
for run in RUNS:
    d, im, _, _ = load(run)
    for var, x in [("all", im), ("audited", im[im.multi_topic == 0])]:
        for c in d["classes"]:
            r = dict(run=SHORT[run], variant=var, **{"class": c})
            for nm, g in [("L1", "L1"), ("L4test", "L4-test")]:
                y = x[(x.grp == g) & (x.label == c)]
                r.update(
                    {
                        f"images_{nm}": len(y),
                        f"correct_{nm}": int(y.correct.sum()),
                        f"wrong_{nm}": int((1 - y.correct).sum()),
                        f"households_{nm}": y.household.nunique(),
                        f"households_with_wrong_{nm}": y[y.correct == 0].household.nunique(),
                    }
                )
            r["common"] = r["images_L1"] > 0 and r["images_L4test"] > 0
            r["class_control_ok"] = bool(
                r["common"]
                and min(r["correct_L1"], r["wrong_L1"], r["correct_L4test"], r["wrong_L4test"])
                >= MIN
            )
            if not r["common"]:
                why = "missing from " + ("L1" if r["images_L1"] == 0 else "L4-test")
            elif r["class_control_ok"]:
                why = ""
            else:
                low = [
                    f"{k} {r[k]}"
                    for k in ["correct_L1", "wrong_L1", "correct_L4test", "wrong_L4test"]
                    if r[k] < MIN
                ]
                why = "below " + str(MIN) + ": " + ", ".join(low)
            r["reason_excluded"] = why
            rows.append(r)
sp = pd.DataFrame(rows)
sp.to_csv(f"{OUT}/06_class_support_long.csv", index=False)
au = sp[sp.variant == "audited"]
au.to_csv(f"{OUT}/06_class_support_audited.csv", index=False)
for run in RUNS:  # the class count of class_standardized must match gaps.csv
    n = int(au[(au.run == SHORT[run])].class_control_ok.sum())
    ref = int(
        gaps[(gaps.run == run) & (gaps.analysis == "class_standardized")].classes.dropna().iloc[0]
    )
    cm_ = int(au[(au.run == SHORT[run])].common.sum())
    refc = int(
        gaps[(gaps.run == run) & (gaps.analysis == "common_classes")].classes.dropna().iloc[0]
    )
    assert n == ref and cm_ == refc, (run, n, ref, cm_, refc)
    print(SHORT[run], "common", cm_, "class_standardized", n, "-> matches gaps.csv")

# ---- E. Recompute AUROC_f from the embeddings (ensemble, MSP = softmax(logits / T)) as a check ----
chk = []
for run in RUNS:
    d, im, p, pr = load(run)
    c = im.correct.values.astype(bool)
    img_emb = p["image"].astype(np.float64)
    T = p["text"].astype(np.float64).mean(0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    z0 = d["model"]["logit_scale"] * (
        img_emb @ T.T
    )  # logit_bias is constant across classes, so softmax ignores it
    for var, mask in [("all", np.ones(len(im), bool)), ("audited", (im.multi_topic == 0).values)]:
        z = z0 / fit["runs"][run]["variants"][var]["temperature"]
        z = z - z.max(1, keepdims=True)
        pp = np.exp(z)
        pp /= pp.sum(1, keepdims=True)
        msp = pp.max(1)
        for g in ["L1", "L2", "L3", "L4-test"]:
            s = (im.grp == g).values & mask
            val = auroc(msp[s & c], msp[s & ~c])
            col = "source_value" if g == "L4-test" else "target_value"
            tg = "L1" if g == "L4-test" else g
            ref = gaps[
                (gaps.run == run)
                & (gaps.variant == var)
                & (gaps.analysis == "pooled")
                & (gaps.target == tg)
                & (gaps.score == "msp")
                & (gaps.metric == "auroc_f")
            ][col].iloc[0]
            chk.append(
                dict(
                    run=SHORT[run],
                    variant=var,
                    group=g,
                    recomputed=round(val, 4),
                    gaps_csv=round(ref, 4),
                    abs_diff=round(abs(val - ref), 5),
                )
            )
chk = pd.DataFrame(chk)
chk.to_csv(f"{OUT}/07_recompute_check.csv", index=False)
print(chk.to_string())
print(t2.to_string())
print(sh.round(4).T)

# ---- F. Compact visual summary ----
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
flow = t2[["group", "images_pre", "images_post"]]
x = np.arange(len(flow))
width = 0.38
ax1.bar(x - width / 2, flow.images_pre, width, label="Pre-dedup")
ax1.bar(x + width / 2, flow.images_post, width, label="Post-dedup")
ax1.set_title("Cohort size by group")
ax1.set_ylabel("Images")
ax1.set_xticks(x, flow.group, rotation=35, ha="right")
ax1.legend(frameon=False)
ax1.grid(axis="y", alpha=0.25)

plot_gap = a1.copy()
plot_gap["model"] = plot_gap.run
plot_gap["setting"] = plot_gap.variant + " / " + plot_gap.analysis
settings = [
    ("all", "pooled"),
    ("audited", "pooled"),
    ("audited", "common_classes"),
    ("audited", "class_standardized"),
]
labels = ["all / pooled", "audited / pooled", "audited / common", "audited / standardized"]
models = list(plot_gap.model.drop_duplicates())
x = np.arange(len(settings))
for i, model in enumerate(models):
    vals = [
        plot_gap[
            (plot_gap.model == model) & (plot_gap.variant == v) & (plot_gap.analysis == an)
        ].delta.iloc[0]
        for v, an in settings
    ]
    ax2.plot(x, vals, marker="o", label=model)
ax2.axhline(0, color="0.45", linewidth=1)
ax2.set_title("AUROC_f gap: L1 minus L4-test")
ax2.set_ylabel("AUROC_f difference")
ax2.set_xticks(x, labels, rotation=35, ha="right")
ax2.legend(frameon=False)
ax2.grid(axis="y", alpha=0.25)
fig.savefig(OUT / "sensitivity_summary.png", dpi=180)
plt.close(fig)

# ---- F. Collect the tables in one Excel workbook ----
SHEETS = [
    ("1_Cohort_Reconciliation", "01_cohort_reconciliation.csv"),
    ("2_Dedup_By_Group", "02_dedup_by_group.csv"),
    ("3_Composition", "03_composition_by_group.csv"),
    ("4_AUROC_F_Sensitivity_L1", "04_sensitivity_auroc_f_L1.csv"),
    ("5_Filter_Effect", "05_filter_effect.csv"),
    ("6_Class_Support_L1_L4test", "06_class_support_audited.csv"),
    ("7_Sensitivity_L1_L2_L3", "04_sensitivity_auroc_f_all_targets.csv"),
    ("8_Recompute_Check", "07_recompute_check.csv"),
]
with pd.ExcelWriter(f"{OUT}/sensitivity_E1.xlsx", engine="openpyxl") as w:
    for n, f in SHEETS:
        df = pd.read_csv(f"{OUT}/{f}")
        df.to_excel(w, sheet_name=n, index=False)
        ws = w.sheets[n]
        for c in ws[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="DDE6F0")
        ws.freeze_panes = "A2"
        for i, col in enumerate(df.columns, 1):
            ws.column_dimensions[get_column_letter(i)].width = min(
                60, max(10, len(str(col)) + 2, *(len(str(v)) + 2 for v in df[col].head(50)))
            )
print("Wrote", f"{OUT}/sensitivity_E1.xlsx")
