"""Selective prediction over exported frozen-model runs."""
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

METHODS = ('max_confidence', 'margin', 'agreement', 'pid')


def softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)


def pid_score(logits, quality, tau, tau_a):
    q = softmax(logits)
    mu = (q * softmax(quality / tau)[None, :, None]).sum(axis=1)
    # Log probabilities without underflow in the per-template softmax.
    shifted = logits - logits.max(axis=-1, keepdims=True)
    log_q = shifted - np.log(np.exp(shifted).sum(axis=-1, keepdims=True))
    log_mu = np.log(np.maximum(mu, np.finfo(float).tiny))
    divergence = (q * (log_q - log_mu[:, None, :])).sum(axis=-1)
    d = (divergence * softmax(quality / tau_a)).sum(axis=1)
    return 1 / np.maximum(d, 1e-10)


def threshold(scores, correct, target_risk):
    order = np.argsort(-scores, kind='stable')
    ordered = scores[order]
    ends = np.r_[np.flatnonzero(ordered[:-1] != ordered[1:]), len(scores) - 1]
    kept = ends + 1
    errors = np.cumsum(~correct[order])[ends]
    risk = errors / kept
    valid = np.flatnonzero(risk <= target_risk)
    if not len(valid):
        return dict(status='unavailable', reason='No nonempty threshold meets target risk',
                    threshold=None)
    j = valid[-1]
    return dict(status='available', threshold=float(ordered[ends[j]]), risk=float(risk[j]),
                coverage=float(kept[j] / len(scores)), kept=int(kept[j]))


def load_run(directory, language):
    root = Path(directory)
    def read(name):
        return json.loads((root / name).read_text())
    if read('status.json')['state'] != 'complete':
        raise ValueError('Selector requires a complete model run')
    provenance, index, meta = (read(n) for n in
                             ('provenance.json', 'text_index.json', 'model_meta.json'))
    groups = [g for g in index['rows'] if g['language'] == language]
    if not groups:
        raise ValueError('No templates for requested language')
    classes = index['class_order']
    if classes != provenance['class_order']:
        raise ValueError('Class order mismatch')
    with (root / 'predictions.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['condition'] == f'{language}_ensemble']
    if [r['id'] for r in rows] != provenance['image_order']:
        raise ValueError('Image order mismatch')
    image = np.load(root / 'image_embeddings.npy').astype(float)
    text = np.load(root / 'text_embeddings.npy').astype(float)[[g['row'] for g in groups]]
    cosine = np.load(root / 'scores.npz')[f'{language}_ensemble'].astype(float)
    scale, bias = meta['logit_scale'], meta['logit_bias'] or 0
    logits = scale * np.einsum('nd,pcd->npc', image, text) + bias
    final = scale * cosine + bias
    expected = (len(rows), len(groups), len(classes))
    if logits.shape != expected or final.shape != (len(rows), len(classes)):
        raise ValueError('Score dimensions mismatch')
    if not np.isfinite(logits).all() or not np.isfinite(final).all():
        raise ValueError('Nonfinite logits')
    pred = final.argmax(axis=1)
    if [classes[p] for p in pred] != [r['prediction'] for r in rows]:
        raise ValueError('Ensemble prediction mismatch')
    correct = np.array([r['gold'] == r['prediction'] for r in rows])
    ordered = np.sort(cosine, axis=1)
    scores = dict(max_confidence=softmax(final).max(axis=1),
                  margin=ordered[:, -1] - ordered[:, -2],
                  agreement=(logits.argmax(axis=-1) == pred[:, None]).mean(axis=1))
    signature = dict(model=provenance['config'], revision=provenance['resolved_model_revision'],
                     language=language, templates=[g['template'] for g in groups],
                     preprocess=meta.get('image_processor'), scale=scale, bias=bias)
    return dict(rows=rows, logits=logits, correct=correct, scores=scores,
                signature=signature, provenance=provenance, classes=classes)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def fit_selectors(run, config, output):
    cfg = json.loads(Path(config).read_text())
    required = ('language', 'target_risk', 'tau_grid', 'tau_a_grid')
    if any(cfg.get(k) is None for k in required):
        raise ValueError('Config requires language, target_risk, tau_grid and tau_a_grid')
    language = cfg['language']
    risk = cfg['target_risk']
    grids = [cfg['tau_grid'], cfg['tau_a_grid']]
    if language not in ('en', 'vi', 'vi_nodiac') or not 0 <= risk <= 1:
        raise ValueError('Invalid language or target_risk')
    if any(not g or any(not np.isfinite(t) or t <= 0 for t in g) for g in grids):
        raise ValueError('PID grids must contain positive finite numbers')
    data = load_run(run, language)
    rows = data['rows']
    if data['provenance']['split'] != 'dev' or any(r.get('domain') != 'source' for r in rows):
        raise ValueError('Fit requires source-dev')
    if any(r.get('dev_role') not in ('fit', 'calibration') for r in rows):
        raise ValueError('Source-dev requires dev_role=fit/calibration')
    fit = np.array([r['dev_role'] == 'fit' for r in rows])
    cal = ~fit
    if not fit.any() or not cal.any():
        raise ValueError('Both fit and calibration rows are required')
    artifact = dict(version=1, config=cfg, signature=data['signature'],
                    source_provenance=data['provenance'], methods={}, pid=None,
                    score_definitions=dict(max_confidence='max softmax ensemble logits',
                                           margin='top1 minus top2 ensemble cosine',
                                           agreement='fraction matching ensemble prediction',
                                           pid='1/max(weighted KL disagreement,1e-10)'))
    if np.unique(data['correct'][fit]).size == 2:
        logits = data['logits'][fit]
        quality = (logits - logits.mean(axis=0, keepdims=True)).max(axis=-1).mean(axis=0)
        best, best_auc = None, -1
        for tau in sorted(set(grids[0])):
            for tau_a in sorted(set(grids[1])):
                auc = roc_auc_score(data['correct'][fit], pid_score(logits, quality, tau, tau_a))
                if auc > best_auc:
                    best_auc, best = float(auc), dict(tau=tau, tau_a=tau_a)
        artifact['pid'] = dict(**best, quality=quality.tolist(), fit_auroc=best_auc)
        data['scores']['pid'] = pid_score(data['logits'], quality, **best)
    else:
        artifact['methods']['pid'] = dict(status='unavailable', threshold=None,
                                          reason='PID fit requires both correct and wrong predictions')
    for name, scores in data['scores'].items():
        artifact['methods'][name] = threshold(scores[cal], data['correct'][cal], risk)
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'selectors.json', artifact)


def apply_selectors(run, artifact, output):
    saved = json.loads(Path(artifact).read_text())
    data = load_run(run, saved['config']['language'])
    if data['signature'] != saved['signature']:
        raise ValueError('Model/template protocol mismatch; agree on a compatible run before applying')
    if saved['pid'] is not None:
        pid = saved['pid']
        data['scores']['pid'] = pid_score(data['logits'], np.array(pid['quality']),
                                          pid['tau'], pid['tau_a'])
    records = []
    for i, row in enumerate(data['rows']):
        record = dict(id=row['id'], domain=row.get('domain', ''),
                      split=data['provenance']['split'], gold=row['gold'],
                      prediction=row['prediction'], correct=int(data['correct'][i]))
        for name in METHODS:
            score = data['scores'].get(name)
            method = saved['methods'][name]
            record[name] = '' if score is None else float(score[i])
            record[f'{name}_keep'] = (int(score[i] >= method['threshold'])
                                     if method['status'] == 'available' else '')
        records.append(record)
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    with (out / 'selector_scores.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    write_json(out / 'metadata.json', dict(artifact=str(Path(artifact).resolve()), selectors=saved,
                                          run=str(Path(run).resolve()),
                                          provenance=data['provenance'], class_order=data['classes']))
