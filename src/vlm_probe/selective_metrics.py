"""Threshold transfer evaluation; labels never change the frozen selector."""
import csv
import json
from pathlib import Path

import numpy as np

from .selectors import METHODS, write_json


def curve(scores, correct):
    order = np.argsort(-scores, kind='stable')
    ends = np.r_[np.flatnonzero(np.diff(scores[order]) != 0), len(order) - 1]
    kept = ends + 1
    coverage = kept / len(order)
    risk = np.cumsum(~correct[order])[ends] / kept
    return coverage, risk, scores[order][ends]


def statistics(scores, keep, correct, grid):
    result = {'accuracy': float(correct.mean())}
    if scores is not None:
        coverage, risk, _ = curve(scores, correct)
        result['aurc'] = float(np.sum(risk * np.diff(np.r_[0, coverage])))
        for level in grid:
            idx = np.flatnonzero(coverage <= level)
            result[f'coverage_at_{level}'] = float(coverage[idx[-1]]) if len(idx) else 0.
            result[f'risk_at_{level}'] = float(risk[idx[-1]]) if len(idx) else None
    if keep is not None:
        result.update(coverage=float(keep.mean()),
                      risk=float((~correct[keep]).mean()) if keep.any() else None)
    return result


def read_input(path, domain):
    path = Path(path)
    meta = json.loads((path / 'metadata.json').read_text())
    with (path / 'selector_scores.csv').open() as f:
        rows = list(csv.DictReader(f))
    if not rows or len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Empty input or duplicate image IDs')
    if any(r['domain'] != domain or r['split'] != 'test' for r in rows):
        raise ValueError('Evaluation requires source-test and target-test')
    if meta['provenance']['split'] != 'test' or meta['selectors']['version'] != 2:
        raise ValueError('Invalid split or legacy artifact')
    info = meta['provenance']
    model, signature = info['model'], meta['selectors']['signature']
    language = signature['language']
    actual = dict(model=model['id'], revision=model.get('resolved_revision'),
                  language=language,
                  templates=[p['template'] for p in info['prompts'] if p['language'] == language],
                  preprocess=model.get('image_processor'), scale=model['logit_scale'],
                  bias=model['logit_bias'] or 0)
    if signature != actual:
        raise ValueError('Model/template protocol mismatch')
    images = meta['provenance']['images']
    if [r['id'] for r in rows] != [im['id'] for im in images]:
        raise ValueError('Image order mismatch')
    correct = np.array([r['gold'] == r['prediction'] for r in rows])
    if any(str(int(c)) != r['correct'] or r['gold'] != im['label']
           for r, im, c in zip(rows, images, correct)):
        raise ValueError('Incorrect correctness/gold column')
    methods = {}
    for name in METHODS:
        score_values = [r[name] for r in rows]
        scores = None if all(s == '' for s in score_values) else np.array(score_values, float)
        if scores is not None and not np.isfinite(scores).all():
            raise ValueError('Nonfinite scores')
        method = meta['selectors']['methods'][name]
        keep = None
        if method['status'] == 'available':
            if scores is None:
                raise ValueError('Available method lacks scores')
            keep = scores >= method['threshold']
            if [str(int(k)) for k in keep] != [r[f'{name}_keep'] for r in rows]:
                raise ValueError('Keep does not match frozen threshold')
        elif any(r[f'{name}_keep'] != '' for r in rows):
            raise ValueError('Unavailable threshold has keep decisions')
        methods[name] = (scores, keep)
    hashes = [im.get('sha256') for im in images]
    if not all(hashes) or len(set(hashes)) != len(hashes):
        raise ValueError('Missing or duplicate image hashes')
    return dict(meta=meta, rows=rows, correct=correct, methods=methods,
                labels=np.array([r['gold'] for r in rows]), hashes=set(hashes))


def interval(values):
    valid = [v for v in values if v is not None and np.isfinite(v)]
    return dict(ci95=np.quantile(valid, [.025, .975]).tolist() if len(valid) >= 2 else None,
                valid_resamples=len(valid))


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)


def evaluate_transfer(source, target, config, output):
    cfg = json.loads(Path(config).read_text())
    grid, count, seed = (cfg[k] for k in
                         ('coverage_grid', 'bootstrap_resamples', 'bootstrap_seed'))
    if (not isinstance(grid, list) or not grid or
            any(not isinstance(x, (float, int)) or not 0 < x <= 1 for x in grid) or
            type(count) is not int or count < 2 or type(seed) is not int or seed < 0):
        raise ValueError('Provide coverage_grid in (0,1], resamples >= 2 and nonnegative seed')
    data = {'source': read_input(source, 'source'), 'target': read_input(target, 'target')}
    artifact = data['source']['meta']['selectors']
    if artifact != data['target']['meta']['selectors']:
        raise ValueError('Source and target must use the same frozen artifact')
    dev = artifact['source_provenance']['images']
    if not dev or not all(im.get('sha256') for im in dev):
        raise ValueError('Missing source-dev image hashes')
    dev_hashes = {im['sha256'] for im in dev}
    if (dev_hashes & (data['source']['hashes'] | data['target']['hashes']) or
            data['source']['hashes'] & data['target']['hashes']):
        raise ValueError('Image hash overlap between dev/test or domains')
    rng = np.random.default_rng(seed)
    points, samples, curves, summary = {}, {}, [], []
    for domain, d in data.items():
        points[domain], samples[domain] = {}, {m: [] for m in METHODS}
        groups = [np.flatnonzero(d['labels'] == c) for c in np.unique(d['labels'])]
        for name, (scores, keep) in d['methods'].items():
            point = statistics(scores, keep, d['correct'], grid)
            points[domain][name] = point
            summary.append(dict(domain=domain, method=name, n=len(d['rows']),
                                classes=len(d['meta']['class_order']),
                                kept=int(keep.sum()) if keep is not None else None,
                                errors_kept=int((~d['correct'][keep]).sum())
                                if keep is not None else None,
                                threshold=artifact['methods'][name]['threshold'],
                                status=artifact['methods'][name]['status'],
                                reason=artifact['methods'][name].get('reason'), **point,
                                risk_minus_target=point['risk'] - artifact['config']['target_risk']
                                if point.get('risk') is not None else None,
                                exceeds_target=point['risk'] > artifact['config']['target_risk']
                                if point.get('risk') is not None else None))
            if scores is not None:
                cov, risk, thresholds = curve(scores, d['correct'])
                curves.extend(dict(domain=domain, method=name, coverage=float(c), risk=float(r),
                                   threshold=float(t)) for c, r, t in zip(cov, risk, thresholds))
        for _ in range(count):
            idx = np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])
            for name, (scores, keep) in d['methods'].items():
                samples[domain][name].append(statistics(
                    scores[idx] if scores is not None else None,
                    keep[idx] if keep is not None else None, d['correct'][idx], grid))
    comparisons = []
    for domain in data:
        for name in METHODS[1:]:
            comparisons.extend(compare(domain, name, 'max_confidence', points[domain][name],
                                       points[domain]['max_confidence'], samples[domain][name],
                                       samples[domain]['max_confidence']))
    for name in METHODS:
        comparisons.extend(compare('target-source', name, name, points['target'][name],
                                   points['source'][name], samples['target'][name],
                                   samples['source'][name]))
    for row in summary:
        domain, name = row['domain'], row['method']
        for key in points[domain][name]:
            ci = interval([s.get(key) for s in samples[domain][name]])
            row[key + '_ci_low'] = ci['ci95'][0] if ci['ci95'] else None
            row[key + '_ci_high'] = ci['ci95'][1] if ci['ci95'] else None
            row[key + '_valid_resamples'] = ci['valid_resamples']
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'metrics.json', dict(config=cfg, summary=summary, comparisons=comparisons,
               provenance={d: v['meta'] for d, v in data.items()},
               aurc_definition='sum(group risk * coverage increment)',
               bootstrap='95% percentile, images within class, frozen source artifact'))
    write_csv(out / 'summary.csv', summary)
    write_csv(out / 'curves.csv', curves)
    write_csv(out / 'comparisons.csv', comparisons)
    plot(out, curves, summary, artifact['config']['target_risk'])
    lines = ['# Threshold transfer', '',
             'CI: 95% class-stratified image bootstrap; source artifact stays fixed.',
             'Coverage requests use the largest achievable coverage not exceeding the request.',
             'Different achieved coverage is not an exact matched-coverage comparison.',
             'Class counts, label granularity and image quality can confound domain differences.',
             '', '| Domain | Selector | Accuracy | AURC | Coverage | Risk |',
             '|---|---|---|---|---|---|']
    lines += ['| ' + ' | '.join(str(r.get(k)) for k in
               ('domain', 'method', 'accuracy', 'aurc', 'coverage', 'risk')) + ' |' for r in summary]
    (out / 'report.md').write_text('\n'.join(lines) + '\n')


def compare(domain, method, reference, a, b, draws_a, draws_b):
    rows = []
    for metric in sorted(a.keys() & b.keys()):
        value = a[metric] - b[metric] if a[metric] is not None and b[metric] is not None else None
        draws = [x[metric] - y[metric] if x[metric] is not None and y[metric] is not None
                 else None for x, y in zip(draws_a, draws_b)]
        rows.append(dict(domain=domain, method=method, reference=reference, metric=metric,
                         delta=value, **interval(draws)))
    return rows


def plot(out, curves, summary, target_risk):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), constrained_layout=True)
    for ax, domain in zip(axes, ('source', 'target')):
        for name in METHODS:
            rows = [r for r in curves if r['domain'] == domain and r['method'] == name]
            if rows:
                x, y = [r['coverage'] for r in rows], [r['risk'] for r in rows]
                ax.step([0] + x, [y[0]] + y, where='pre', label=name)
        ax.set(title=domain, xlabel='Coverage', ylabel='Risk', xlim=(0, 1), ylim=(0, 1))
        if ax.lines:
            ax.legend(fontsize=8)
    fig.savefig(out / 'risk_coverage.png', dpi=150)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), constrained_layout=True)
    for ax, metric in zip(axes, ('risk', 'coverage')):
        for domain, offset in (('source', -.15), ('target', .15)):
            ax.scatter([], [], color='C0' if domain == 'source' else 'C1', label=domain)
            rows = [r for r in summary if r['domain'] == domain]
            for i, row in enumerate(rows):
                value = row.get(metric)
                if value is not None:
                    lo, hi = row[metric + '_ci_low'], row[metric + '_ci_high']
                    ax.scatter(i + offset, value, color='C0' if domain == 'source' else 'C1',
                               label=None)
                    if lo is not None:
                        ax.vlines(i + offset, lo, hi, color='C0' if domain == 'source' else 'C1')
        if metric == 'risk':
            ax.axhline(target_risk, color='gray', linestyle='--', label='Target risk')
        ax.set(xticks=range(4), xticklabels=METHODS, ylabel=metric, ylim=(-.03, 1.03))
        ax.tick_params(axis='x', rotation=25)
        ax.legend(fontsize=8)
    fig.savefig(out / 'threshold_transfer.png', dpi=150)
    plt.close(fig)
