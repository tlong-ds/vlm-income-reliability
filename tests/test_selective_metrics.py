import json

import numpy as np
import pytest

from test_selectors import config, make_run, save
from vlm_probe.selective_metrics import compare, curve, evaluate_transfer, interval, statistics
from vlm_probe.selectors import apply_selectors, fit_selectors


def test_curve_ties_and_empty_selection():
    scores = np.array([3., 2., 2., 1.])
    correct = np.array([True, True, False, False])
    cov, risk, _ = curve(scores, correct)
    np.testing.assert_allclose(cov, [.25, .75, 1])
    np.testing.assert_allclose(risk, [0, 1/3, .5])
    stats = statistics(scores, np.zeros(4, bool), correct, [.1, .5])
    assert stats['aurc'] == pytest.approx(7/24)
    assert stats['risk'] is None
    assert stats['risk_at_0.1'] is None
    assert stats['coverage_at_0.5'] == .25
    assert statistics(scores, None, np.ones(4, bool), [1])['aurc'] == 0
    assert statistics(scores, None, np.zeros(4, bool), [1])['aurc'] == 1


def test_ci_and_paired_identity():
    assert interval([None, .2])['ci95'] is None
    row = compare('source', 'a', 'a', {'risk': .2}, {'risk': .2},
                  [{'risk': .1}, {'risk': .5}], [{'risk': .1}, {'risk': .5}])[0]
    assert row['ci95'] == [0, 0]


def test_transfer_end_to_end(tmp_path):
    fit_selectors(make_run(tmp_path / 'dev'), config(tmp_path), tmp_path / 'fit')
    artifact = tmp_path / 'fit' / 'selectors.json'
    for domain in ('source', 'target'):
        run = make_run(tmp_path / domain, 'test', domain)
        apply_selectors(run, artifact, tmp_path / (domain + '-scores'))
    cfg = tmp_path / 'metric-config.json'
    save(cfg, dict(coverage_grid=[.5, 1], bootstrap_resamples=10, bootstrap_seed=7))
    def evaluate(out):
        evaluate_transfer(tmp_path / 'source-scores', tmp_path / 'target-scores', cfg,
                          tmp_path / out)
    evaluate('report')
    evaluate('again')
    first = (tmp_path / 'report' / 'metrics.json').read_text()
    assert first == (tmp_path / 'again' / 'metrics.json').read_text()
    assert len(json.loads(first)['summary']) == 8
    assert (tmp_path / 'report' / 'risk_coverage.png').stat().st_size > 1000
    metadata = tmp_path / 'target-scores' / 'metadata.json'
    info = json.loads(metadata.read_text())
    info['provenance']['images'][0]['sha256'] = 'source-0'
    save(metadata, info)
    with pytest.raises(ValueError, match='overlap'):
        evaluate('bad')


@pytest.mark.parametrize('mutation,message', [
    ('keep', 'Keep'), ('correct', 'correctness'), ('split', 'source-test'),
    ('model', 'protocol'), ('artifact', 'same frozen'), ('duplicate', 'duplicate')])
def test_reject_invalid_inputs(tmp_path, mutation, message):
    import csv
    fit_selectors(make_run(tmp_path / 'dev'), config(tmp_path), tmp_path / 'fit')
    artifact = tmp_path / 'fit' / 'selectors.json'
    for domain in ('source', 'target'):
        apply_selectors(make_run(tmp_path / domain, 'test', domain), artifact,
                        tmp_path / (domain + '-scores'))
    root = tmp_path / 'target-scores'
    if mutation in ('model', 'artifact'):
        path = root / 'metadata.json'
        meta = json.loads(path.read_text())
        if mutation == 'model':
            meta['provenance']['model']['image_processor'] = {'size': 1}
        else:
            meta['selectors']['config']['target_risk'] = .8
        save(path, meta)
    else:
        path = root / 'selector_scores.csv'
        with path.open() as f:
            rows = list(csv.DictReader(f))
        if mutation == 'keep':
            rows[0]['margin_keep'] = str(1-int(rows[0]['margin_keep']))
        elif mutation == 'correct':
            rows[0]['correct'] = str(1-int(rows[0]['correct']))
        elif mutation == 'split':
            rows[0]['split'] = 'dev'
        else:
            rows[1]['id'] = rows[0]['id']
        with path.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    cfg = tmp_path / 'metric.json'
    save(cfg, dict(coverage_grid=[1], bootstrap_resamples=5, bootstrap_seed=7))
    with pytest.raises(ValueError, match=message):
        evaluate_transfer(tmp_path / 'source-scores', root, cfg, tmp_path / 'bad')
