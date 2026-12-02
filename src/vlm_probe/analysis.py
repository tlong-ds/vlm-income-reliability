"""E1: does confidence error ranking (AUROC_f) drop from the source level to the targets, and
does a threshold chosen on the source keep its risk/coverage there?

Inputs: one run per checkpoint over the same images (each with a `household` column) and a
protocol folder (protocol/dollarstreet). CPU only: works on the saved embeddings.

Per run and variant ('all' = every image, 'audited' = protocol exclusions applied):
  1. temperature and PID are fit on source `dev` households, thresholds on source `calib`
  2. point metrics for the source `test` households and for every target level
  3. household cluster bootstrap; draws are shared by all scores and runs (paired)
  4. 'audited' only: AUROC_f gaps on common classes and class-standardized (within-class)
Writes summary.csv, gaps.csv, groups.csv, exclusions.csv, fit.json, report.md, risk_coverage.png.
"""
import csv
import json
import subprocess
from pathlib import Path

import numpy as np

from . import scores as S
from .bootstrap import cluster_draws, interval
from .data import sha256
from .datasets.dollarstreet import class_map_matches
from .reliability import class_standardized_auroc, curve, statistics, threshold
from .run import git_state, load_run, write_json

VARIANTS = ("all", "audited")
CLASS_METRICS = ("accuracy", "auroc_f", "augrc")


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)


def load_protocol(directory):
    d = Path(directory)
    spec = json.loads((d / "protocol.json").read_text(encoding="utf-8"))
    audit = d / "label_audit.csv"
    pool_file = d / spec["prompts"] if spec.get("prompts") else None
    files = {p.name: sha256(p) for p in sorted(d.iterdir()) if p.is_file()}
    if pool_file:
        files[f"prompts:{pool_file.name}"] = sha256(pool_file)
    return dict(dir=d, spec=spec, analysis=spec["analysis"], files=files,
                households={r["household"]: r for r in read_csv(d / "households.csv")},
                flagged={r["id"] for r in read_csv(audit) if r.get("exclude", "").strip() == "1"}
                if audit.exists() else set(),
                pool=json.loads(pool_file.read_text(encoding="utf-8")) if pool_file else None)


def prepare(run, protocol):
    """Arrays for one run, with protocol consistency checks."""
    a = protocol["analysis"]
    if protocol["pool"] is not None and run.info.get("prompt_pool") != protocol["pool"]:
        raise ValueError(f"{run.path} used a different prompt pool than the protocol")
    source = (run.info.get("data") or {}).get("source") or {}
    cmap = protocol["dir"] / "class_map.csv"
    if source.get("class_map_sha256") and cmap.exists() and \
            not class_map_matches(source["class_map_sha256"], cmap, protocol["spec"]):
        raise ValueError(f"{run.path} was built from a different class_map.csv")
    if "household" not in run.extra:
        raise ValueError(f"{run.path} has no household column")
    homes = protocol["households"]
    household = np.array(run.extra["household"])
    unknown = sorted(set(household) - homes.keys())
    if unknown:
        raise ValueError(f"Households missing from households.csv: {unknown[:5]}")
    per_template, logits, cosine = S.ensemble(run, a["language"])
    n = len(household)
    flags = dict(multi_topic=np.array([str(v) == "1" for v in
                                       run.extra.get("multi_topic", ["0"] * n)]),
                 label_audit=np.isin(run.image_ids, sorted(protocol["flagged"])))
    if set(a["exclude"]) - flags.keys():
        raise ValueError(f"Unknown exclusions: {sorted(set(a['exclude']) - flags.keys())}")
    excluded = np.zeros(n, bool)
    for name in a["exclude"]:
        excluded |= flags[name]
    return dict(run=run, per_template=per_template, logits=logits, cosine=cosine,
                labels=run.labels, correct=logits.argmax(axis=1) == run.labels,
                household=household, flags=flags, excluded=excluded,
                level=np.array([homes[h]["level"] for h in household]),
                role=np.array([homes[h]["role"] for h in household]))


def selections(d, a, variant):
    keep = ~d["excluded"] if variant == "audited" else np.ones(len(d["labels"]), bool)
    src = d["level"] == a["source"]
    out = {role: np.flatnonzero(keep & src & (d["role"] == role)) for role in ("dev", "calib")}
    out[a["source"]] = np.flatnonzero(keep & src & (d["role"] == "test"))
    for t in a["targets"]:
        out[t] = np.flatnonzero(keep & (d["level"] == t) & (d["role"] == "target"))
    return out


def fit(d, sel, a):
    dev, calib = sel["dev"], sel["calib"]
    if not len(dev) or not len(calib):
        raise ValueError("Source dev and calib households need images")
    temperature = S.fit_temperature(d["logits"][dev], d["labels"][dev], a["temperature_grid"])
    pid = S.fit_pid(d["per_template"][dev], d["correct"][dev], a["pid"]["tau_grid"],
                    a["pid"]["tau_a_grid"]) if "pid" in a["scores"] else None
    scores = S.compute(d["per_template"], d["logits"], d["cosine"], temperature, pid,
                       a["scores"])
    thresholds = {name: {f"{t['kind']}_{t['value']}": threshold(
        s[calib], d["correct"][calib], t["kind"], t["value"]) for t in a["thresholds"]}
        for name, s in scores.items()}
    return dict(temperature=temperature, pid=pid, scores=scores, thresholds=thresholds)


def stats(d, model, idx, a):
    return {name: statistics(s[idx], d["correct"][idx], a["coverage_grid"],
                             model["thresholds"][name]) for name, s in model["scores"].items()}


def class_control(d, model, src, tgt, src_draws, tgt_draws, a):
    """AUROC_f etc. on classes present in both groups, and class-standardized AUROC_f.
    src/tgt and every draw are arrays of image indices."""
    y = d["labels"]
    common = np.intersect1d(y[src], y[tgt])
    minimum = a["class_control"]["min_per_outcome"]

    def enough(idx, c):
        ok = d["correct"][idx][y[idx] == c]
        return ok.sum() >= minimum and (~ok).sum() >= minimum

    eligible = [int(c) for c in common if enough(src, c) and enough(tgt, c)]
    weights = {c: int((y[src] == c).sum() + (y[tgt] == c).sum()) for c in eligible}
    rows = []
    for name, s in model["scores"].items():
        def common_stats(idx):
            idx = idx[np.isin(y[idx], common)]
            out = statistics(s[idx], d["correct"][idx]) if len(idx) else {}
            return {m: out.get(m) for m in CLASS_METRICS}

        def standardized(idx):
            sub, ok, lab = s[idx], d["correct"][idx], y[idx]
            return class_standardized_auroc(
                {c: (sub[lab == c], ok[lab == c]) for c in eligible}, weights)

        analyses = dict(common_classes=(common_stats, CLASS_METRICS),
                        class_standardized=(lambda i: {"auroc_f": standardized(i)},
                                            ("auroc_f",)))
        for analysis, (fn, metrics) in analyses.items():
            point_t, point_s = fn(tgt), fn(src)
            draws = [(fn(t), fn(u)) for t, u in zip(tgt_draws, src_draws)]  # image indices
            for metric in metrics:
                rows.append(dict(analysis=analysis, score=name, metric=metric,
                                 classes=len(common) if analysis == "common_classes"
                                 else len(eligible),
                                 **gap(point_t[metric], point_s[metric],
                                       [(x[metric], z[metric]) for x, z in draws])))
    return rows


def gap(target, source, draws):
    delta = None if target is None or source is None else target - source
    return dict(target_value=target, source_value=source, delta=delta, **interval(
        [None if x is None or z is None else x - z for x, z in draws]))


def analyze(runs, protocol_dir, output):
    protocol = load_protocol(protocol_dir)
    a = protocol["analysis"]
    out = Path(output)
    if out.exists():
        raise FileExistsError(f"{out} exists; use a new output folder")
    if len({Path(r).name for r in runs}) != len(runs):
        raise ValueError("Run folders need distinct names (they label every output row)")
    data = [prepare(load_run(r), protocol) for r in runs]
    first = data[0]
    for d in data[1:]:  # paired draws need identical rows, households and exclusions
        if d["run"].image_ids != first["run"].image_ids or \
                d["run"].class_ids != first["run"].class_ids or \
                not np.array_equal(d["household"], first["household"]) or \
                not np.array_equal(d["excluded"], first["excluded"]):
            raise ValueError("Runs must share images, classes, households and exclusions")
    rng = np.random.default_rng(a["bootstrap"]["seed"])
    groups = [a["source"], *a["targets"]]
    draws = {}
    for variant in VARIANTS:  # fixed order: draws are reproducible and shared by all runs
        sel = selections(first, a, variant)
        for g in groups:
            homes = first["household"][sel[g]]
            draws[variant, g] = cluster_draws(homes, a["bootstrap"]["resamples"], rng) \
                if len(homes) else []

    summary, gaps, group_rows, fits, curves = [], [], [], {}, {}
    for d in data:
        name = d["run"].path.name
        fits[name] = dict(run=str(d["run"].path.resolve()), model=d["run"].info["model"]["id"],
                          revision=d["run"].info["model"]["revision"], variants={})
        for variant in VARIANTS:
            sel = selections(d, a, variant)
            model = fit(d, sel, a)
            fits[name]["variants"][variant] = dict(
                temperature=model["temperature"], thresholds=model["thresholds"],
                temperature_at_grid_edge=model["temperature"] in (
                    min(a["temperature_grid"]), max(a["temperature_grid"])),
                pid=None if model["pid"] is None else {k: v for k, v in model["pid"].items()
                                                       if k != "quality"},
                pid_unavailable=None if model["pid"] or "pid" not in a["scores"]
                else "source dev has only correct or only wrong predictions")
            point, sampled = {}, {}
            for g in [*groups, "dev", "calib"]:
                idx = sel[g]
                group_rows.append(dict(run=name, variant=variant, group=g,
                                       households=len(set(d["household"][idx])),
                                       images=len(idx), correct=int(d["correct"][idx].sum()),
                                       wrong=int((~d["correct"][idx]).sum()),
                                       classes=len(set(d["labels"][idx]))))
            for g in groups:
                idx = sel[g]
                if not len(idx):
                    continue
                point[g] = stats(d, model, idx, a)
                sampled[g] = [stats(d, model, idx[k], a) for k in draws[variant, g]]
                for score, metrics in point[g].items():
                    for metric, value in metrics.items():
                        summary.append(dict(run=name, variant=variant, group=g, score=score,
                                            metric=metric, value=value, **interval(
                                                [s[score][metric] for s in sampled[g]])))
                if variant == "audited" and "msp" in model["scores"]:
                    coverage, risk, _, _ = curve(model["scores"]["msp"][idx], d["correct"][idx])
                    curves[name, g] = (coverage, risk)
            src = a["source"]
            for t in a["targets"]:
                if t not in point or src not in point:
                    continue
                for score in point[t]:
                    for metric in point[t][score]:
                        gaps.append(dict(run=name, variant=variant, analysis="pooled",
                                         target=t, source=src, score=score, metric=metric,
                                         **gap(point[t][score][metric], point[src][score][metric],
                                               [(x[score][metric], z[score][metric]) for x, z
                                                in zip(sampled[t], sampled[src])])))
                if variant == "audited":
                    src_draws = [sel[src][k] for k in draws[variant, src]]
                    tgt_draws = [sel[t][k] for k in draws[variant, t]]
                    gaps += [dict(run=name, variant=variant, target=t, source=src, **row)
                             for row in class_control(d, model, sel[src], sel[t], src_draws,
                                                      tgt_draws, a)]

    out.mkdir(parents=True)
    write_csv(out / "summary.csv", summary)
    write_csv(out / "gaps.csv", gaps)
    write_csv(out / "groups.csv", group_rows)
    write_csv(out / "exclusions.csv", exclusions(first))
    describe = subprocess.run(["git", "describe", "--tags", "--always", "--dirty"],
                              capture_output=True, text=True).stdout.strip() or None
    write_json(out / "fit.json", dict(
        runs=fits, analysis=a, score_definitions=S.DEFINITIONS,
        protocol=dict(dir=str(protocol["dir"].resolve()), status=protocol["spec"].get("status"),
                      files=protocol["files"], flagged_images=len(protocol["flagged"])),
        git=dict(**git_state(), describe=describe),
        bootstrap="household cluster, 95% percentile; draws shared across scores and runs; "
                  "source thresholds fixed (calibration uncertainty excluded)"))
    (out / "report.md").write_text(report(gaps, group_rows, a, describe), encoding="utf-8")
    plot(out / "risk_coverage.png", curves, groups)
    return out


def exclusions(d):
    rows = []
    for level in sorted(set(d["level"])):
        m = d["level"] == level
        rows.append(dict(level=level, images=int(m.sum()),
                         **{k: int((v & m).sum()) for k, v in d["flags"].items()},
                         excluded=int((d["excluded"] & m).sum()),
                         excluded_share=float(d["excluded"][m].mean())))
    return rows


def fmt(v, signed=False):
    if v is None or v == "":
        return "–"
    return (f"{v:+.3f}" if signed else f"{v:.3f}") if isinstance(v, float) else str(v)


def report(gaps, group_rows, a, describe):
    src = a["source"]
    lines = ["# E1 report", "",
             f"Protocol/git: `{describe}`. Variant `audited` unless noted. Gap = target − {src} "
             "(source = test households only). CI: 95% household cluster bootstrap; "
             "`n` = resamples where the statistic is defined. Wide CIs are not evidence of no "
             "difference; risk rising at a fixed threshold is not evidence of worse ranking.", ""]
    lines += ["## Groups", "", "| Run | Variant | Group | Households | Images | Correct | Wrong |",
              "|---|---|---|---|---|---|---|"]
    lines += [f"| {r['run']} | {r['variant']} | {r['group']} | {r['households']} | {r['images']} "
              f"| {r['correct']} | {r['wrong']} |" for r in group_rows]

    def table(title, keep):
        rows = [g for g in gaps if keep(g)]
        out = ["", f"## {title}", "", "| Run | Variant | Analysis | Target | Score | Metric | "
               f"Target | {src} | Δ | 95% CI | n |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        out += [f"| {g['run']} | {g['variant']} | {g['analysis']} | {g['target']} | {g['score']} "
                f"| {g['metric']} "
                f"| {fmt(g['target_value'])} | {fmt(g['source_value'])} | {fmt(g['delta'], True)} | "
                f"{fmt(g['ci_low'], True)} … {fmt(g['ci_high'], True)} | {g['valid_resamples']} |"
                for g in rows]
        return out if rows else []

    lines += table("RQ1 · AUROC_f gap (pooled, both variants)",
                   lambda g: g["analysis"] == "pooled" and g["metric"] == "auroc_f")
    lines += table("RQ2 · source threshold transfer",
                   lambda g: g["analysis"] == "pooled" and g["variant"] == "audited" and
                   g["metric"].endswith(("_risk", "_coverage")))
    lines += table("RQ3 · class control (AUROC_f)",
                   lambda g: g["analysis"] != "pooled" and g["metric"] == "auroc_f")
    lines += ["", "Full tables: `gaps.csv`, `summary.csv`; exclusion rates per level: "
              "`exclusions.csv`; fitted temperature, PID and thresholds: `fit.json`."]
    return "\n".join(lines) + "\n"


def plot(path, curves, groups):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    runs = list(dict.fromkeys(r for r, _ in curves))
    fig, axes = plt.subplots(1, max(len(runs), 1), figsize=(5.5 * max(len(runs), 1), 4),
                             squeeze=False, constrained_layout=True)
    for ax, name in zip(axes[0], runs):
        for g in groups:
            if (name, g) in curves:
                coverage, risk = curves[name, g]
                ax.step(np.r_[0, coverage], np.r_[risk[0], risk], where="pre", label=g)
        ax.set(title=f"{name} · msp · audited", xlabel="Coverage", ylabel="Selective risk",
               xlim=(0, 1), ylim=(0, 1))
        ax.legend(fontsize=8)
    fig.savefig(path, dpi=150)
    plt.close(fig)
