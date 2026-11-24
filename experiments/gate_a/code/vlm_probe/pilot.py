"""Pilot of the v2 proposal on precomputed embeddings (numpy only; no GPU needed here).

Question the pilot answers: with a frozen dual encoder, does a threshold calibrated on European
GeoDE images keep its risk on the other regions, and does the label language (en vs vi) change
the drift? Pipeline: source splits -> prototypes (Z, O2, M1) -> temperature -> thresholds on
source-calibration -> fixed-threshold transfer (Delta_FT) and matched-coverage (Delta_FC).

Everything here is exploratory pilot code. Nothing is tuned on target labels; target labels are
only used to *report* risk. M1/M2 follow the proposal in simplified form (see NOTES in report).
"""

import csv
import json
import math
from pathlib import Path

import numpy as np

from . import selective as sel
from .selective import _rankdata

SOURCE_REGION = "Europe"
RULES = ("q80", "q90", "sgr5", "sgr10")
RULE_RISK = {"sgr5": 0.05, "sgr10": 0.10}


# ---------------------------------------------------------------- data / splits

def build_manifest(meta_rows, labels, per_cell, seed, exists):
    """Cap images per (region, object). meta_rows: dicts with file, object, region, ip_country.

    Keeps only classes present in `labels` and files for which exists(file) is True (so a partly
    downloaded GeoDE works). Returns a list of dicts sorted by file.
    """
    rng = np.random.default_rng(seed)
    classes = {r["object"] for r in labels}
    cells = {}
    for r in sorted(meta_rows, key=lambda r: r["file"]):
        if r["object"] in classes and exists(r["file"]):
            cells.setdefault((r["region"], r["object"]), []).append(r)
    out = []
    for key in sorted(cells):
        rows = cells[key]
        if per_cell and len(rows) > per_cell:
            rows = [rows[i] for i in sorted(rng.choice(len(rows), per_cell, replace=False))]
        out.extend(rows)
    return sorted(out, key=lambda r: r["file"])


def make_splits(y, region, seed=0, fractions=(0.3, 0.3, 0.4), source=SOURCE_REGION, groups=None):
    """Source images -> dev_a, dev_b, cal, test; other regions -> target.

    dev = dev_a + dev_b: dev_a builds image prototypes, dev_b selects temperature and M1 (a, b),
    so prototypes never see the data used to choose their own mixing weights. cal picks tau.
    Without `groups` the split is stratified by class, by image id. With `groups` (e.g. Dollar
    Street households) whole groups go to one split, so no household is in both cal and test.
    """
    rng = np.random.default_rng(seed)
    split = np.array(["target"] * len(y), dtype=object)
    if groups is not None:
        groups = np.asarray(groups)
        src = np.flatnonzero(region == source)
        names = ("dev_a", "dev_b", "cal", "test")
        edges = np.cumsum([0.6 * fractions[0], 0.4 * fractions[0], fractions[1], fractions[2]])
        ids, sizes = np.unique(groups[src], return_counts=True)
        order = rng.permutation(len(ids))
        done, assign = 0, {}
        for i in order:
            k = min(int(np.searchsorted(edges, done / len(src), side="right")), 3)
            assign[ids[i]] = names[k]
            done += sizes[i]
        split[src] = [assign[g] for g in groups[src]]
        return split
    for c in np.unique(y[region == source]):
        idx = np.flatnonzero((region == source) & (y == c))
        idx = idx[rng.permutation(len(idx))]
        n_dev = int(round(fractions[0] * len(idx)))
        n_cal = int(round(fractions[1] * len(idx)))
        n_a = int(round(0.6 * n_dev))
        split[idx[:n_a]] = "dev_a"
        split[idx[n_a:n_dev]] = "dev_b"
        split[idx[n_dev:n_dev + n_cal]] = "cal"
        split[idx[n_dev + n_cal:]] = "test"
    split[region != source] = "target"
    return split


# ---------------------------------------------------------------- geometry

def normalize(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def class_means(img, y, idx, n_classes, fallback):
    """Normalised class mean of images in idx; classes with no image fall back to `fallback`."""
    mu = np.array(fallback, dtype=np.float64, copy=True)
    for c in range(n_classes):
        sel_c = idx[y[idx] == c]
        if len(sel_c):
            mu[c] = normalize(img[sel_c].mean(axis=0))
    return mu


def text_margin(t):
    """m_c = 1 - max_{j != c} cos(t_c, t_j), within the same language and class set."""
    s = t @ t.T
    np.fill_diagonal(s, -np.inf)
    return 1.0 - s.max(axis=1)


def knn_separability(img, y, idx, n_classes, k=5, folds=5, seed=0):
    """Per-class accuracy of cosine kNN, cross-fitted on source images idx (NaN if no samples)."""
    rng = np.random.default_rng(seed)
    fold = np.zeros(len(idx), dtype=int)
    for c in range(n_classes):
        pos = np.flatnonzero(y[idx] == c)
        fold[pos[rng.permutation(len(pos))]] = np.arange(len(pos)) % folds
    correct = np.zeros(len(idx), dtype=bool)
    for f in range(folds):
        te, tr = idx[fold == f], idx[fold != f]
        if len(te) == 0 or len(tr) == 0:
            continue
        sim = img[te] @ img[tr].T
        kk = min(k, len(tr))
        nn = np.argpartition(-sim, kk - 1, axis=1)[:, :kk]
        votes = np.zeros((len(te), n_classes))
        for j in range(kk):
            np.add.at(votes, (np.arange(len(te)), y[tr][nn[:, j]]), 1)
        correct[fold == f] = votes.argmax(axis=1) == y[te]
    out = np.full(n_classes, np.nan)
    for c in range(n_classes):
        m = y[idx] == c
        if m.any():
            out[c] = correct[m].mean()
    return out


def class_groups(sep, margin, k=3, seed=0, iters=50):
    """M2 groups: k-means on standardised (separability, text margin) -> G(c) in [0, k)."""
    x = np.column_stack([np.nan_to_num(sep, nan=np.nanmean(sep)), margin])
    x = (x - x.mean(axis=0)) / np.maximum(x.std(axis=0), 1e-12)
    k = min(k, len(x))
    order = np.argsort(x.sum(axis=1))
    centers = x[order[np.linspace(0, len(x) - 1, k).astype(int)]].copy()
    rng = np.random.default_rng(seed)
    for _ in range(iters):
        g = ((x[:, None, :] - centers[None]) ** 2).sum(-1).argmin(axis=1)
        new = np.array([x[g == j].mean(axis=0) if (g == j).any() else x[rng.integers(len(x))]
                        for j in range(k)])
        if np.allclose(new, centers):
            break
        centers = new
    return g


# ---------------------------------------------------------------- systems (Z, O2, M1)

def system_from_logits(name, cond, logits, y, fit_idx, score="msp", w=None):
    temp = sel.fit_temperature(logits[fit_idx], y[fit_idx])
    sc = sel.scores(logits, temp)
    return {"name": name, "cond": cond, "w": w, "temperature": temp, "pred": sc["pred"],
            "conf": sc[score], "correct": sc["pred"] == y, "logits": logits}


def make_system(name, cond, img, y, w, scale, fit_idx, score="msp"):
    return system_from_logits(name, cond, scale * (img @ w.T), y, fit_idx, score, w)


def tip_logits(x, t, scale, cache_x, cache_y, alpha, beta, n_classes):
    """Tip-Adapter (training-free, Zhang et al. 2022): zero-shot logits + alpha * A @ onehot.

    A = exp(-beta * (1 - cos(x, cache image))). The cache is the same labelled source images
    (dev_a) that build the O2/M1 prototypes, so Tip-Adapter and M1 see identical supervision.
    Cache images match themselves exactly; those rows (dev_a) are never evaluated.
    """
    affinity = np.exp(-beta * (1.0 - x @ cache_x.T))
    return scale * (x @ t.T) + alpha * (affinity @ np.eye(n_classes)[cache_y])


def fit_tip(img, y, t, scale, idx_a, idx_b, n_classes, grid_alpha=None, grid_beta=None):
    """Pick (alpha, beta) on dev_b by AURC (tie-break NLL), the same objective as M1."""
    grid_alpha = np.array([0.5, 1, 2, 5, 10, 20, 50]) if grid_alpha is None else grid_alpha
    grid_beta = np.array([1, 2, 5, 10, 20]) if grid_beta is None else grid_beta
    best = None
    for a in grid_alpha:
        for b in grid_beta:
            logits = tip_logits(img[idx_b], t, scale, img[idx_a], y[idx_a], a, b, n_classes)
            temp = sel.fit_temperature(logits, y[idx_b])
            p = sel.softmax(logits, temp)
            pred = p.argmax(axis=1)
            nll = -np.log(np.clip(p[np.arange(len(idx_b)), y[idx_b]], 1e-12, None)).mean()
            key = (sel.aurc(p.max(axis=1), pred == y[idx_b]), nll)
            if best is None or key < best[0]:
                best = (key, float(a), float(b))
    return {"alpha": best[1], "beta": best[2], "dev_b_objective": best[0]}


def mix_prototypes(t, mu, alpha):
    a = np.broadcast_to(np.asarray(alpha, dtype=float), (len(t),))[:, None]
    return normalize(a * t + (1 - a) * mu)


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def fit_m1(img, y, t, mu, scale, idx_b, grid_a=None, grid_b=None, cov=0.8, objective="aurc"):
    """Pick (a, b) in alpha_c = sigmoid(a + b * z(m_c)) and the best global alpha on dev_b.

    Objective "aurc" (default): area under the risk-coverage curve on dev_b, tie-break by NLL.
    The first pilot used selective risk at `cov` (objective="risk"); at ~95% accuracy that was 0
    for every candidate, so selection fell to the NLL tie-break and b was always 0.
    alpha=0 is O2 (source prototypes), alpha=1 is Z (text). dev_b never built the prototypes.
    """
    m = text_margin(t)
    z = (m - m.mean()) / max(m.std(), 1e-12)
    grid_a = np.linspace(-3, 3, 13) if grid_a is None else grid_a
    grid_b = np.array([-2.0, -1.0, 0.0, 1.0, 2.0]) if grid_b is None else grid_b

    def evaluate_alpha(alpha):
        logits = scale * (img[idx_b] @ mix_prototypes(t, mu, alpha).T)
        temp = sel.fit_temperature(logits, y[idx_b])
        p = sel.softmax(logits, temp)
        pred = p.argmax(axis=1)
        conf = p.max(axis=1)
        if objective == "aurc":
            primary = sel.aurc(conf, pred == y[idx_b])
        else:
            primary = sel.apply_threshold(conf, pred == y[idx_b],
                                          sel.quantile_threshold(conf, cov))["risk"]
        nll = -np.log(np.clip(p[np.arange(len(idx_b)), y[idx_b]], 1e-12, None)).mean()
        return (primary, nll)

    best_ab = min(((evaluate_alpha(_sigmoid(a + b * z)), a, b) for a in grid_a for b in grid_b),
                  key=lambda r: r[0])
    best_g = min(((evaluate_alpha(g), g) for g in np.linspace(0, 1, 11)), key=lambda r: r[0])
    return {"a": float(best_ab[1]), "b": float(best_ab[2]),
            "alpha_c": _sigmoid(best_ab[1] + best_ab[2] * z), "alpha_global": float(best_g[1]),
            "dev_b_objective": {"alpha_c": best_ab[0], "alpha_global": best_g[0]}}


# ---------------------------------------------------------------- cluster bootstrap

class ClusterSampler:
    """Draw bootstrap positions 0..n-1, resampling whole clusters (households) with replacement.

    With all-unique labels this is the ordinary image bootstrap. Images of one Dollar Street
    household are strongly correlated, so counting them as independent gives optimistic CIs.
    """

    def __init__(self, labels):
        labels = np.asarray(labels)
        self.n = len(labels)
        _, inv = np.unique(labels, return_inverse=True)
        self.k = int(inv.max()) + 1 if self.n else 0
        self.iid = self.k == self.n
        if not self.iid:
            order = np.argsort(inv, kind="stable")
            bounds = np.searchsorted(inv[order], np.arange(self.k + 1))
            self.members = [order[bounds[i]:bounds[i + 1]] for i in range(self.k)]

    def draw(self, rng):
        if self.iid:
            return rng.integers(0, self.n, self.n)
        pick = rng.integers(0, self.k, self.k)
        return np.concatenate([self.members[i] for i in pick])


def _sampler(clusters, idx):
    return ClusterSampler(np.arange(len(idx)) if clusters is None else np.asarray(clusters)[idx])


# ---------------------------------------------------------------- matched coverage

COVERAGES = (0.6, 0.7, 0.8, 0.9)


def default_pools(idx_test, domains):
    return {"source_test": idx_test, **domains,
            "ALL_TARGETS": np.concatenate(list(domains.values()))}


def _pooled(name):
    return name.startswith("source_test") or name.startswith("ALL_") or name.endswith("[shared]")


def matched_coverage(systems, idx_test, domains, coverages=COVERAGES, resamples=300, seed=0,
                     pools=None, clusters=None):
    """Risk of every system at the SAME coverage on each domain (exact, random tie-break).

    Per-domain top-c by own confidence needs no labels, so it is the Delta_FC-style comparison,
    not a deployable threshold. ci = image bootstrap of the risk at that coverage.
    """
    rows = []
    pools = pools or default_pools(idx_test, domains)
    for sname, s in systems.items():
        conf, correct = s["conf"], s["correct"]
        for dom, idx in pools.items():
            for c in coverages:
                point = sel.risk_at_coverage(conf[idx], correct[idx], c, seed)
                ci = (sel.bootstrap_ci(lambda i, idx=idx, c=c: sel.risk_at_coverage(
                    conf[idx][i], correct[idx][i], c, seed), len(idx),
                    groups=None if clusters is None else np.asarray(clusters)[idx],
                    resamples=resamples, seed=seed)
                      if _pooled(dom) else [float("nan")] * 2)
                rows.append({"system": s["name"], "cond": s["cond"], "domain": dom,
                             "coverage": c, "risk": point, "ci_lo": ci[0], "ci_hi": ci[1],
                             "n": len(idx)})
    return rows


def paired_matched_coverage(systems, pairs, domains, coverages=COVERAGES, resamples=1000,
                            seed=0, pools=None, clusters=None):
    """Paired bootstrap (images, or whole households when `clusters` is given) of risk(b) - risk(a) at the same coverage, same images.

    pairs: list of (key_a, key_b) into `systems`. Each resample draws one set of image indices and
    applies it to every system, so differences are paired. A fixed random tie-break (same for all
    systems) gives exact coverage. Without `clusters` resampling is by image (optimistic when
    images share a household/photographer). Returns rows with the observed diff and a 95% CI.
    """
    keys = sorted({k for pair in pairs for k in pair})
    rows = []
    pools = pools or {**domains, "ALL_TARGETS": np.concatenate(list(domains.values()))}

    def risks(idx, rng_idx):
        n = len(rng_idx)
        tie = np.random.default_rng(seed).permutation(n)
        ks = [max(1, math.ceil(c * n)) for c in coverages]
        out = {}
        for key in keys:
            conf, correct = systems[key]["conf"][idx][rng_idx], systems[key]["correct"][idx][rng_idx]
            order = np.lexsort((tie, -conf))
            wrong = np.cumsum(~correct[order])
            out[key] = np.array([wrong[k - 1] / k for k in ks])
        return out

    for dom, idx in pools.items():
        observed = risks(idx, np.arange(len(idx)))
        rng = np.random.default_rng([seed, len(idx)])
        sampler = _sampler(clusters, idx)
        boots = [risks(idx, sampler.draw(rng)) for _ in range(resamples)]
        for a, b in pairs:
            d_obs = observed[b] - observed[a]
            d_boot = np.array([r[b] - r[a] for r in boots])
            lo, hi = np.quantile(d_boot, [0.025, 0.975], axis=0)
            for j, c in enumerate(coverages):
                rows.append({"a": a, "b": b, "domain": dom, "coverage": c,
                             "risk_a": observed[a][j], "risk_b": observed[b][j],
                             "diff_b_minus_a": d_obs[j], "ci_lo": lo[j], "ci_hi": hi[j],
                             "excludes_zero": bool(lo[j] > 0 or hi[j] < 0), "n": len(idx)})
    return rows


# ---------------------------------------------------------------- thresholds and evaluation

def thresholds(system, idx_cal, delta=0.05):
    conf, correct = system["conf"][idx_cal], system["correct"][idx_cal]
    out = {"q80": sel.quantile_threshold(conf, 0.8), "q90": sel.quantile_threshold(conf, 0.9)}
    for rule, r in RULE_RISK.items():
        g = sel.sgr_threshold(conf, correct, r, delta)
        out[rule] = None if g is None else g["tau"]
    return out


def group_thresholds(system, idx_cal, group_of_class, cov=0.8, min_n=20):
    """M2: tau per predicted-class group, learned on cal by quantile; tiny groups use global tau."""
    conf, pred = system["conf"][idx_cal], system["pred"][idx_cal]
    g_all = group_of_class[pred]
    glob = sel.quantile_threshold(conf, cov)
    taus = np.full(group_of_class.max() + 1, glob)
    for g in range(len(taus)):
        if (g_all == g).sum() >= min_n:
            taus[g] = sel.quantile_threshold(conf[g_all == g], cov)
    return taus


def _boot_delta(conf, correct, tau, idx_s, idx_t, tau_vec_fn=None, resamples=500, seed=0,
                clusters=None):
    rng = np.random.default_rng(seed)
    samp_s, samp_t = _sampler(clusters, idx_s), _sampler(clusters, idx_t)
    tau_t = tau if tau_vec_fn is None else tau_vec_fn

    def risk(idx, tv):
        keep = conf[idx] >= (tv[idx] if isinstance(tv, np.ndarray) else tv)
        n = keep.sum()
        return np.nan if n == 0 else (~correct[idx][keep]).sum() / n

    d, rt = np.empty(resamples), np.empty(resamples)
    for b in range(resamples):
        s = idx_s[samp_s.draw(rng)]
        t = idx_t[samp_t.draw(rng)]
        rt[b] = risk(t, tau_t)
        d[b] = rt[b] - risk(s, tau_t)
    def ci(v):
        ok = v[~np.isnan(v)]
        return (np.quantile(ok, [0.025, 0.975]).tolist() if len(ok) > resamples * 0.5
                else [np.nan, np.nan])

    return ci(rt), ci(d)


def evaluate(system, taus, group_info, idx_test, domains, resamples=500, sources=None,
             baselines=None, clusters=None):
    """Rows for source-test and every target domain. group_info = (G, group taus) or None.

    sources: {name: idx} source subsets (default only "source_test"); baselines: {domain: source
    name} choosing which source subset a target is compared with (default "source_test"). Used so
    a target covering only some classes is compared with the source restricted to those classes.
    """
    sources = {"source_test": idx_test, **(sources or {})}
    baselines = baselines or {}
    conf, correct, pred = system["conf"], system["correct"], system["pred"]
    rules = dict(taus)
    if group_info is not None:
        rules["q80_group"] = group_info[1]
    rows = []
    for rule, tau in rules.items():
        if tau is None:
            continue
        # per-sample thresholds for the group rule; scalar otherwise
        tv = tau[group_info[0][pred]] if rule == "q80_group" else tau
        base = {}
        for dom, idx in [*sources.items(), *domains.items()]:
            st = sel.apply_threshold(conf[idx], correct[idx], tv[idx] if rule == "q80_group" else tv)
            row = {"system": system["name"], "cond": system["cond"], "rule": rule, "domain": dom,
                   "n": len(idx), "acc": float(correct[idx].mean()),
                   "auroc_f": sel.auroc_f(conf[idx], correct[idx]),
                   "aurc": sel.aurc(conf[idx], correct[idx]),
                   "tau": float(np.mean(tau)) if rule == "q80_group" else float(tau),
                   **{k: st[k] for k in ("n_accepted", "coverage", "risk",
                                         "confident_error_rate")}}
            rl = RULE_RISK.get(rule)
            row["violates_r_star"] = (None if rl is None or np.isnan(st["risk"])
                                      else bool(st["risk"] > rl))
            if dom in sources:
                base[dom] = st
                row["baseline"] = dom
                row.update(risk_ci_lo=np.nan, risk_ci_hi=np.nan, d_ft=np.nan, d_ft_lo=np.nan,
                           d_ft_hi=np.nan, d_cov=np.nan, d_fc=np.nan)
            else:
                bname = baselines.get(dom, "source_test")
                bidx = sources[bname]
                row["baseline"] = bname
                rci, dci = _boot_delta(conf, correct, tau, bidx, idx,
                                       tau_vec_fn=tv if rule == "q80_group" else None,
                                       resamples=resamples, clusters=clusters)
                row.update(risk_ci_lo=rci[0], risk_ci_hi=rci[1],
                           d_ft=st["risk"] - base[bname]["risk"],
                           d_ft_lo=dci[0], d_ft_hi=dci[1],
                           d_cov=st["coverage"] - base[bname]["coverage"])
                cov_c = {"q80": 0.8, "q90": 0.9}.get(rule)
                if cov_c is not None:  # matched coverage: target quantile (unlabelled) vs source
                    t_d = sel.quantile_threshold(conf[idx], cov_c)
                    t_s = sel.quantile_threshold(conf[bidx], cov_c)
                    row["d_fc"] = (sel.apply_threshold(conf[idx], correct[idx], t_d)["risk"] -
                                   sel.apply_threshold(conf[bidx], correct[bidx], t_s)["risk"])
                else:
                    row["d_fc"] = np.nan
            rows.append(row)
    return rows


def compare_delta_ft(sys_a, sys_b, tau_a, tau_b, idx_test, idx_target, resamples=1000, seed=0,
                     clusters=None):
    """Paired bootstrap (images, or households if `clusters`) of (Delta_FT of b) - (Delta_FT of a) on the same images (H2a)."""
    rng = np.random.default_rng(seed)
    samp_s, samp_t = _sampler(clusters, idx_test), _sampler(clusters, idx_target)

    def risk(s, tau, idx):
        keep = s["conf"][idx] >= tau
        return np.nan if keep.sum() == 0 else (~s["correct"][idx][keep]).sum() / keep.sum()

    def delta(s, tau, i_s, i_t):
        return risk(s, tau, i_t) - risk(s, tau, i_s)

    point = delta(sys_b, tau_b, idx_test, idx_target) - delta(sys_a, tau_a, idx_test, idx_target)
    boots = np.empty(resamples)
    for b in range(resamples):
        i_s = idx_test[samp_s.draw(rng)]
        i_t = idx_target[samp_t.draw(rng)]
        boots[b] = delta(sys_b, tau_b, i_s, i_t) - delta(sys_a, tau_a, i_s, i_t)
    ok = boots[~np.isnan(boots)]
    ci = np.quantile(ok, [0.025, 0.975]).tolist() if len(ok) > resamples * 0.5 else [np.nan] * 2
    return {"diff": float(point), "ci": ci}


# ---------------------------------------------------------------- Dollar Street analyses

LOW_LEVELS, HIGH_LEVELS = ("DS:L1", "DS:L2"), ("DS:L3", "DS:L4")


def country_composition(region, country, household, top=5):
    """Per income level: images, countries, households and the top countries (confounding check)."""
    out = {}
    for lvl in sorted({r for r in region if str(r).startswith("DS:")}):
        m = np.asarray(region) == lvl
        cs = np.asarray(country, dtype=object)[m]
        hh = {(c, h) for c, h in zip(cs, np.asarray(household, dtype=object)[m])}
        vals, cnt = np.unique(cs, return_counts=True)
        o = np.argsort(-cnt)[:top]
        out[lvl] = {"n_images": int(m.sum()), "n_countries": int(len(vals)), "n_households": len(hh),
                    "top_countries": [(str(vals[i]), int(cnt[i])) for i in o]}
    return out


def class_breakdown(systems, keys, y, classes, region, idx_test, geo_idx, taus_rule="q80"):
    """Per class: DS low (L1+L2) / high (L3+L4) / all vs the same class on source-test and GeoDE.

    n_accepted/risk use the source-calibrated tau of `taus_rule`. Lets us see which classes
    (and which topic -> class mappings) drive the Dollar Street failure.
    """
    reg = np.asarray(region)
    groups = {"low": np.flatnonzero(np.isin(reg, LOW_LEVELS)),
              "high": np.flatnonzero(np.isin(reg, HIGH_LEVELS))}
    groups["all"] = np.concatenate([groups["low"], groups["high"]])
    rows = []
    for key in keys:
        s = systems[key]
        tau = s["taus"].get(taus_rule)
        for c in sorted(set(y[groups["all"]])):
            def sub(idx):
                return idx[y[idx] == c]
            src, geo = sub(idx_test), sub(geo_idx)
            row = {"system": s["name"], "cond": s["cond"], "class": classes[c],
                   "src_n": len(src), "src_acc": float(s["correct"][src].mean()) if len(src) else np.nan,
                   "geode_n": len(geo),
                   "geode_acc": float(s["correct"][geo].mean()) if len(geo) else np.nan}
            for g, gi in groups.items():
                m = sub(gi)
                keep = m[s["conf"][m] >= tau] if tau is not None else m[:0]
                row.update({f"ds_{g}_n": len(m),
                            f"ds_{g}_acc": float(s["correct"][m].mean()) if len(m) else np.nan,
                            f"ds_{g}_n_accepted": len(keep),
                            f"ds_{g}_risk": float((~s["correct"][keep]).mean()) if len(keep) else np.nan})
            rows.append(row)
    return rows


def within_country_gap(correct, region, country, household, min_n=20, resamples=500, seed=0):
    """Accuracy gap high (L3+L4) minus low (L1+L2) income, raw and within country.

    The within-country estimate averages per-country gaps over countries with >= min_n images in
    both groups (weight 1/(1/n_low + 1/n_high)); the bootstrap resamples households inside each
    country x group. If the gap survives, income is not only a stand-in for country mix.
    """
    reg, ctry, hh = np.asarray(region), np.asarray(country, dtype=object), np.asarray(household, dtype=object)
    low = np.flatnonzero(np.isin(reg, LOW_LEVELS))
    high = np.flatnonzero(np.isin(reg, HIGH_LEVELS))
    raw = float(correct[high].mean() - correct[low].mean())
    shared = [c for c in sorted(set(ctry[low]) & set(ctry[high]))
              if (ctry[low] == c).sum() >= min_n and (ctry[high] == c).sum() >= min_n]
    if not shared:
        return {"raw_gap": raw, "within_gap": float("nan"), "countries": []}
    cells = {}
    for c in shared:
        for g, pool in (("low", low), ("high", high)):
            idx = pool[ctry[pool] == c]
            cells[(c, g)] = (idx, ClusterSampler(hh[idx]))

    def estimate(rng=None):
        num = den = 0.0
        for c in shared:
            accs, ns = [], []
            for g in ("low", "high"):
                idx, samp = cells[(c, g)]
                take = idx if rng is None else idx[samp.draw(rng)]
                accs.append(correct[take].mean())
                ns.append(len(take))
            w = 1.0 / (1.0 / max(ns[0], 1) + 1.0 / max(ns[1], 1))
            num += w * (accs[1] - accs[0])
            den += w
        return num / den

    rng = np.random.default_rng(seed)
    boots = np.array([estimate(rng) for _ in range(resamples)])
    return {"raw_gap": raw, "within_gap": float(estimate()),
            "within_ci": np.quantile(boots, [0.025, 0.975]).tolist(), "countries": shared,
            "n_low": int(sum(len(cells[(c, "low")][0]) for c in shared)),
            "n_high": int(sum(len(cells[(c, "high")][0]) for c in shared))}


# ---------------------------------------------------------------- orchestration

def run_pilot(data, protos, scale, out_dir, cfg=None):
    """data: img (N,d), y (N,), region (N,), classes (list). protos: {cond: (C,d) text embeddings}.

    Returns the results dict and writes results.csv, geometry.csv, summary.json, report.md.
    """
    cfg = {"seed": 0, "resamples": 500, "k_groups": 3, "main_conds": ["en/en", "vi/vi"],
           **(cfg or {})}
    img, y, region = data["img"].astype(np.float64), np.asarray(data["y"]), np.asarray(data["region"])
    # Bootstrap unit: household for Dollar Street, image otherwise (labels unique per image).
    clusters = np.asarray(data["cluster"]) if data.get("cluster") is not None else None
    if clusters is None and data.get("household") is not None and data.get("country") is not None:
        ctry_all, hh_all = np.asarray(data["country"], dtype=object), np.asarray(data["household"], dtype=object)
        clusters = np.array([f"{c}|{h}" if str(r).startswith("DS:") else f"img{i}"
                             for i, (r, c, h) in enumerate(zip(region, ctry_all, hh_all))], dtype=object)
    n_classes = len(data["classes"])
    source = cfg.get("source", SOURCE_REGION)
    # A Dollar Street source (e.g. "DS:L4") is split by household, not by image.
    split_groups = clusters if str(source).startswith("DS:") else None
    split = make_splits(y, region, cfg["seed"], source=source, groups=split_groups)
    idx = {s: np.flatnonzero(split == s) for s in ("dev_a", "dev_b", "cal", "test", "target")}
    dev = np.concatenate([idx["dev_a"], idx["dev_b"]])
    domains = {r: np.flatnonzero(region == r) for r in sorted(set(region)) if r != source}
    if min(len(idx["cal"]), len(idx["test"]), len(idx["dev_b"])) == 0 or not domains:
        raise ValueError(f"Need {source} images (dev/cal/test) and at least one other region")
    # Dollar Street targets ("DS:<level>") cover only some classes: compare them with the source
    # restricted to those classes, and show GeoDE regions on the same classes as a bridge.
    ds_dom = {r: i for r, i in domains.items() if str(r).startswith("DS:")}
    geo_dom = {r: i for r, i in domains.items() if r not in ds_dom}
    sources, baselines, eval_domains = {}, {}, dict(domains)
    pools = default_pools(idx["test"], domains)
    if ds_dom:
        shared = np.unique(y[np.concatenate(list(ds_dom.values()))])
        src_shared = idx["test"][np.isin(y[idx["test"]], shared)]
        sources["source_test[shared]"] = src_shared
        geo_all = np.concatenate(list(geo_dom.values())) if geo_dom else np.array([], dtype=int)
        geo_shared = geo_all[np.isin(y[geo_all], shared)]
        ds_all = np.concatenate(list(ds_dom.values()))
        if len(geo_shared):
            eval_domains["GeoDE[shared]"] = geo_shared
        eval_domains["DS_ALL"] = ds_all
        baselines = {d: "source_test[shared]" for d in [*ds_dom, "GeoDE[shared]", "DS_ALL"]}
        pools = {"source_test": idx["test"], "source_test[shared]": src_shared, **geo_dom,
                 **({"GeoDE[shared]": geo_shared} if len(geo_shared) else {}), **ds_dom,
                 **({"ALL_GEODE": geo_all} if len(geo_all) else {}), "ALL_DS": ds_all}

    sep = knn_separability(img, y, dev, n_classes, seed=cfg["seed"])
    mu = class_means(img, y, idx["dev_a"], n_classes, fallback=next(iter(protos.values())))
    systems, rows, geo, meta = {}, [], [], {"m1": {}, "tip": {}, "temperatures": {}, "groups": {}}

    systems["O2/source_prototypes"] = make_system("O2", "src", img, y, mu, scale, idx["dev_b"])
    for cond, t in protos.items():
        t = normalize(np.asarray(t, dtype=np.float64))
        m = text_margin(t)
        fit = fit_m1(img, y, t, mu, scale, idx["dev_b"])
        meta["m1"][cond] = {k: v for k, v in fit.items() if k != "alpha_c"}
        groups = class_groups(sep, m, cfg["k_groups"], cfg["seed"])
        meta["groups"][cond] = groups.tolist()
        tip = fit_tip(img, y, t, scale, idx["dev_a"], idx["dev_b"], n_classes)
        meta["tip"][cond] = tip
        variants = {
            "Z": make_system("Z", cond, img, y, t, scale, idx["dev_b"]),
            "M1_global": make_system("M1_global", cond, img, y,
                                     mix_prototypes(t, mu, fit["alpha_global"]), scale,
                                     idx["dev_b"]),
            "M1": make_system("M1", cond, img, y, mix_prototypes(t, mu, fit["alpha_c"]), scale,
                              idx["dev_b"]),
            "Tip": system_from_logits(
                "Tip", cond, tip_logits(img, t, scale, img[idx["dev_a"]], y[idx["dev_a"]], tip["alpha"],
                                        tip["beta"], n_classes), y, idx["dev_b"], w=t),
        }
        for vname, s in variants.items():
            systems[f"{vname}|{cond}"] = s
            meta["temperatures"][f"{vname}|{cond}"] = s["temperature"]
            taus = thresholds(s, idx["cal"])
            ginfo = (groups, group_thresholds(s, idx["cal"], groups))
            s["taus"] = taus
            rows += evaluate(s, taus, ginfo, idx["test"], eval_domains, cfg["resamples"],
                             sources=sources, baselines=baselines, clusters=clusters)
        a = np.array([float(np.dot(mu[c], t[c])) for c in range(n_classes)])
        z = systems[f"Z|{cond}"]
        q80 = z["taus"]["q80"]
        for c in range(n_classes):
            # geometry uses GeoDE targets; a Dollar-Street-only run falls back to its levels
            tgt_idx = np.concatenate(list((geo_dom or ds_dom).values()))
            kt = tgt_idx[(y[tgt_idx] == c)]
            keep = kt[z["conf"][kt] >= q80]
            ks = idx["test"][y[idx["test"]] == c]
            ksk = ks[z["conf"][ks] >= q80]
            geo.append({"cond": cond, "class": data["classes"][c], "separability": sep[c],
                        "text_margin": m[c], "alignment": a[c], "group": int(groups[c]),
                        "alpha_c": float(fit["alpha_c"][c]),
                        "n_target": len(kt), "n_target_accepted": len(keep),
                        "target_risk": (float((~z["correct"][keep]).mean())
                                        if len(keep) else np.nan),
                        "n_source_test_accepted": len(ksk),
                        "source_risk": float((~z["correct"][ksk]).mean()) if len(ksk) else np.nan})
    for s in list(systems.values())[:1]:  # O2 is language-independent: evaluate once
        s["taus"] = thresholds(s, idx["cal"])
        rows += evaluate(s, s["taus"], None, idx["test"], eval_domains, cfg["resamples"],
                         sources=sources, baselines=baselines, clusters=clusters)

    matched = matched_coverage(systems, idx["test"], domains, resamples=cfg["resamples"] // 2,
                               seed=cfg["seed"], pools=pools, clusters=clusters)

    pairs = []
    for cond in protos:
        pairs += [(f"Tip|{cond}", f"M1|{cond}"), (f"Z|{cond}", f"M1|{cond}"),
                  (f"Z|{cond}", f"Tip|{cond}"), (f"M1_global|{cond}", f"M1|{cond}"),
                  ("O2/source_prototypes", f"M1|{cond}")]
    if "en/en" in protos and "vi/vi" in protos:
        pairs += [(f"{n}|en/en", f"{n}|vi/vi") for n in ("Z", "Tip", "M1")]
    paired_pools = {k: v for k, v in pools.items() if not k.startswith("source_test")}
    paired = paired_matched_coverage(systems, pairs, domains,
                                     resamples=cfg.get("paired_resamples", 1000), seed=cfg["seed"],
                                     pools=paired_pools, clusters=clusters)

    # H2a (pilot): Delta_FT vi vs en on identical images, per target region and pooled
    h2a = {}
    for sysname in ("Z", "M1", "Tip"):
        a_s, b_s = systems.get(f"{sysname}|en/en"), systems.get(f"{sysname}|vi/vi")
        if a_s is None or b_s is None:
            continue
        for rule in ("q80", "sgr10"):
            ta, tb = a_s["taus"].get(rule), b_s["taus"].get(rule)
            if ta is None or tb is None:
                continue
            for dom, di in paired_pools.items():
                base_idx = sources.get(baselines.get(dom, ""), idx["test"])
                h2a[f"{sysname}|{rule}|{dom}"] = compare_delta_ft(
                    a_s, b_s, ta, tb, base_idx, di, seed=cfg["seed"], clusters=clusters)

    # geometry vs. drift: does source geometry rank classes by target-vs-source risk drift?
    corr = {}
    for cond in protos:
        g = [r for r in geo if r["cond"] == cond and r["n_target_accepted"] >= 5
             and r["n_source_test_accepted"] >= 5]
        if len(g) >= 8:
            drift = np.array([r["target_risk"] - r["source_risk"] for r in g])
            for key in ("separability", "text_margin", "alignment"):
                x = np.array([r[key] for r in g], dtype=float)
                ok = ~np.isnan(x)
                rx, rd = _rankdata(x[ok]), _rankdata(drift[ok])
                corr[f"{cond}|{key}"] = (float(np.corrcoef(rx, rd)[0, 1]) if ok.sum() >= 8
                                         and rx.std() > 0 and rd.std() > 0 else float("nan"))
            corr[f"{cond}|n_classes"] = len(g)

    meta["rules_unavailable"] = {k: [r for r, v in s["taus"].items() if v is None]
                                 for k, s in systems.items() if s.get("taus")}
    ds_info, class_rows = None, []
    if ds_dom and data.get("country") is not None:
        country, household = np.asarray(data["country"], dtype=object), np.asarray(
            data["household"], dtype=object)
        ds_idx = np.concatenate(list(ds_dom.values()))
        keys = [f"{n}|{c}" for c in ("en/en", "vi/vi") if c in protos for n in ("Z", "Tip", "M1")]
        class_rows = class_breakdown(systems, keys, y, data["classes"], region, idx["test"],
                                     geo_shared if len(geo_shared) else geo_all)
        gaps = {}
        for key in keys:
            gaps[key] = within_country_gap(systems[key]["correct"], region, country, household,
                                           resamples=cfg["resamples"], seed=cfg["seed"])
        ds_info = {"composition": country_composition(region[ds_idx], country[ds_idx],
                                                      household[ds_idx]),
                   "within_country_gap": gaps, "bootstrap_unit": "household"}
    counts = {"split": {k: int(len(v)) for k, v in idx.items()},
              "regions": {r: int(len(v)) for r, v in domains.items()},
              "source_test_shared": int(len(sources.get("source_test[shared]", [])))}
    result = {"rows": rows, "matched": matched, "paired": paired, "geometry": geo, "class_breakdown": class_rows, "ds": ds_info, "h2a": h2a, "geometry_corr": corr, "meta": meta,
              "counts": counts, "cfg": cfg}
    write_results(result, out_dir)
    return result


# ---------------------------------------------------------------- output

def _clean(v):
    if isinstance(v, (np.floating, float)):
        return None if math.isnan(v) else round(float(v), 5)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return v


def _write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows([{k: _clean(v) for k, v in r.items()} for r in rows])


def write_results(result, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    _write_csv(out / "results.csv", result["rows"])
    _write_csv(out / "geometry.csv", result["geometry"])
    _write_csv(out / "matched_coverage.csv", result["matched"])
    _write_csv(out / "paired_matched_coverage.csv", result["paired"])
    _write_csv(out / "class_breakdown.csv", result["class_breakdown"])
    summary = {k: result[k] for k in ("h2a", "geometry_corr", "meta", "counts", "cfg", "ds")}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2,
                                                 default=_clean))
    (out / "report.md").write_text(render_report(result), encoding="utf-8")


def render_ds_sections(result):
    ds, cb = result.get("ds"), result.get("class_breakdown")
    if not ds:
        return []
    lines = ["## Dollar Street: who is in each income level (confounding check)", "",
             "Bootstrap unit for Dollar Street targets is the household. Income level is not "
             "independent of country, so see the within-country estimate below.", "",
             "| level | images | countries | households | top countries |", "|---|---:|---:|---:|---|"]
    for lvl, c in ds["composition"].items():
        top = ", ".join(f"{k} {v}" for k, v in c["top_countries"])
        lines.append(f"| {lvl} | {c['n_images']} | {c['n_countries']} | {c['n_households']} | {top} |")
    lines += ["", "## Accuracy gap high − low income (L3+L4 minus L1+L2), raw vs within country", "",
              "Within-country: average over countries with ≥20 images in both groups; 95% CI "
              "resamples households. Full-coverage accuracy, no threshold.", "",
              "| system | raw gap | within-country gap [95% CI] | countries | n low / high |",
              "|---|---:|---|---:|---|"]
    for key, g in ds["within_country_gap"].items():
        if g["countries"]:
            lines.append(f"| {key} | {g['raw_gap']:+.3f} | {g['within_gap']:+.3f} "
                         f"[{g['within_ci'][0]:+.3f}, {g['within_ci'][1]:+.3f}] | "
                         f"{len(g['countries'])} | {g['n_low']} / {g['n_high']} |")
        else:
            lines.append(f"| {key} | {g['raw_gap']:+.3f} | no country has both groups | 0 | |")
    if cb:
        for key in sorted({(r["system"], r["cond"]) for r in cb}):
            if key[0] != "Z":
                continue
            sub = sorted((r for r in cb if (r["system"], r["cond"]) == key),
                         key=lambda r: -(r["ds_all_n"] * (1 - np.nan_to_num(r["ds_all_acc"], nan=1))))
            lines += ["", f"## Per-class accuracy, {key[0]} {key[1]} (sorted by number of DS errors)", "",
                      "| class | DS n | DS acc low | DS acc high | GeoDE acc (same class) | source-test acc | "
                      "DS accepted@q80 | DS risk@q80 |", "|---|---:|---:|---:|---:|---:|---:|---:|"]

            def f(v):
                return "–" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.2f}"
            for r in sub:
                lines.append(f"| {r['class']} | {r['ds_all_n']} | {f(r['ds_low_acc'])} | "
                             f"{f(r['ds_high_acc'])} | {f(r['geode_acc'])} | {f(r['src_acc'])} | "
                             f"{r['ds_all_n_accepted']} | {f(r['ds_all_risk'])} |")
    return lines + [""]


def render_report(result):
    rows = result["rows"]
    lines = ["# Pilot report (exploratory)", "",
             f"Counts: {json.dumps(result['counts'])}", "",
             "Δ_FT = risk(target, τ_source) − risk(source-test, τ_source); Δ_FC at matched "
             "coverage. Risk CIs are image bootstraps (no class/cluster structure). Pilot only: "
             "small n, split by image id, no near-duplicate removal, no corruption null (H1), "
             "no Dollar Street, no confirmatory claim.", ""]
    for rule in ("q80", "sgr10", "q80_group"):
        sub = [r for r in rows if r["rule"] == rule and not r["domain"].startswith("source_test")]
        if not sub:
            continue
        lines += [f"## Rule `{rule}`", "",
                  "| system | cond | region | n | acc | cov | risk | Δ_FT [95% CI] | Δ_cov | Δ_FC |",
                  "|---|---|---|---:|---:|---:|---:|---|---:|---:|"]
        def f(v):
            return "–" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.3f}"

        for r in sub:
            lines.append(f"| {r['system']} | {r['cond']} | {r['domain']} | {r['n']} | "
                         f"{f(r['acc'])} | {f(r['coverage'])} | {f(r['risk'])} | {f(r['d_ft'])} "
                         f"[{f(r['d_ft_lo'])}, {f(r['d_ft_hi'])}] | {f(r['d_cov'])} | "
                         f"{f(r['d_fc'])} |")
        lines.append("")
    mc = [r for r in result["matched"] if _pooled(r["domain"])]
    if mc:
        lines += ["## Risk at the same coverage (exact; ties broken at random)", "",
                  "Pooled over all target regions; source-test for reference. Compare systems "
                  "here, not at a fixed τ, because a system that keeps fewer images looks safer.",
                  "", "| system | cond | domain | cov | risk [95% CI] |", "|---|---|---|---:|---|"]
        for r in mc:
            if r["system"] == "M1_global":
                continue
            ci = "" if math.isnan(r["ci_lo"]) else f" [{r['ci_lo']:.4f}, {r['ci_hi']:.4f}]"
            lines.append(f"| {r['system']} | {r['cond']} | {r['domain']} | {r['coverage']:.1f} | "
                         f"{r['risk']:.4f}{ci} |")
        lines.append("")
    pr = [r for r in result["paired"]
          if (r["domain"].startswith("ALL_") or r["domain"].endswith("[shared]"))
          and r["coverage"] in (0.8, 0.9)]
    if pr:
        lines += ["## Paired risk difference at equal coverage (b − a), pooled targets", "",
                  "Same images, same tie-break, image bootstrap (optimistic: ignores class and "
                  "photographer clusters). Negative = b safer. ✓ = 95% CI excludes 0. "
                  "Many pairs: treat single ✓ cautiously.", "",
                  "| a → b | domain | cov | risk a | risk b | diff [95% CI] | |",
                  "|---|---|---:|---:|---:|---|---|"]
        for r in pr:
            lines.append(f"| {r['a']} → {r['b']} | {r['domain']} | {r['coverage']:.1f} | "
                         f"{r['risk_a']:.4f} | "
                         f"{r['risk_b']:.4f} | {r['diff_b_minus_a']:+.4f} "
                         f"[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}] | "
                         f"{'✓' if r['excludes_zero'] else ''} |")
        lines.append("")
    if result["h2a"]:
        lines += ["## H2a (pilot): Δ_FT(vi) − Δ_FT(en), same images", "",
                  "| system | rule | domain | diff | 95% CI |", "|---|---|---|---:|---|"]
        for k, v in result["h2a"].items():
            s, rl, d = k.split("|")
            lines.append(f"| {s} | {rl} | {d} | {v['diff']:+.3f} | "
                         f"[{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}] |")
        lines.append("")
    if result["geometry_corr"]:
        lines += ["## Geometry vs per-class risk drift (Spearman, classes with ≥5 accepted)", "",
                  "```", json.dumps(result["geometry_corr"], indent=1), "```", ""]
    lines += render_ds_sections(result)
    lines += ["## Rules with no certifiable threshold (SGR could not reach r*)", "", "```",
              json.dumps({k: v for k, v in result["meta"]["rules_unavailable"].items() if v},
                         indent=1), "```", ""]
    lines += ["## M1 fits (dev_b)", "", "```", json.dumps(result["meta"]["m1"], indent=1), "```", "",
              "## Tip-Adapter fits (dev_b)", "", "```",
              json.dumps(result["meta"]["tip"], indent=1), "```"]
    return "\n".join(lines) + "\n"
