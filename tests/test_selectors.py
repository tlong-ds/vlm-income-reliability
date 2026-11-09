import csv
import json

import numpy as np
import pytest

from vlm_probe.selectors import (
    apply_selectors, fit_selectors, load_run, pid_score, softmax, threshold,
)


def save(path, value):
    path.write_text(json.dumps(value))


def make_run(root, split='dev', domain='source', classes=None):
    root.mkdir()
    classes = classes or ['a', 'b']
    n, c = 8, len(classes)
    image = np.eye(n, c)
    image[c:] = image[:1]
    text = np.stack([np.eye(c), np.eye(c), np.eye(c)])
    scores = image @ np.eye(c)
    pred = scores.argmax(axis=1)
    rows = []
    for i in range(n):
        gold = pred[i] if i % 2 == 0 else (pred[i] + 1) % c
        rows.append(dict(id=str(i), condition='en_ensemble', gold=classes[gold],
                         prediction=classes[pred[i]], cosine_margin=1., domain=domain,
                         dev_role='fit' if i < 4 else 'calibration'))
    with (root / 'predictions.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    save(root / 'run.json', dict(classes=classes,
         images=[dict(id=r['id'], label=r['gold'], sha256=f'{root.name}-{i}',
                      domain=domain, dev_role=r['dev_role']) for i, r in enumerate(rows)],
         model=dict(id='fake', revision='v1', resolved_revision='v1',
                    logit_scale=2., logit_bias=-1., image_processor={}), split=split,
         prompts=[dict(language='en', template=f't{p}') for p in range(3)]))
    np.savez(root / 'embeddings.npz', image=image, text=text)
    return root


def config(tmp_path):
    path = tmp_path / 'config.json'
    save(path, dict(language='en', tau_grid=[1, .1], tau_a_grid=[1, .1], target_risk=.5))
    return path


def test_baseline_and_logit_contract(tmp_path):
    data = load_run(make_run(tmp_path / 'run'), 'en')
    np.testing.assert_allclose(data['logits'][0], [[1, -1]] * 3)
    assert data['scores']['max_confidence'][0] == pytest.approx(softmax(np.array([1, -1]))[0])
    np.testing.assert_allclose(data['scores']['margin'], 1)
    np.testing.assert_allclose(data['scores']['agreement'], 1)


def test_pid_reference_and_zero_disagreement():
    logits = np.array([[[2., 0.], [0., 2.]]])
    q = softmax(logits)
    mu = q.mean(axis=1)
    d = (q * np.log(q / mu[:, None])).sum(axis=-1).mean(axis=1)
    np.testing.assert_allclose(pid_score(logits, np.zeros(2), 1, 1), 1 / d)
    np.testing.assert_allclose(pid_score(np.zeros((2, 3, 2)), np.zeros(3), 1, 1), 1e10)


def test_threshold_ties_and_unavailable():
    result = threshold(np.array([3., 2., 2., 1.]), np.array([True, True, False, False]), .34)
    assert result['kept'] == 3
    assert result['threshold'] == 2
    assert threshold(np.ones(2), np.zeros(2, dtype=bool), 0)['status'] == 'unavailable'


def test_fit_apply_and_frozen_test_labels(tmp_path):
    source = make_run(tmp_path / 'source')
    fit_selectors(source, config(tmp_path), tmp_path / 'fit')
    artifact = tmp_path / 'fit' / 'selectors.json'
    saved = json.loads(artifact.read_text())
    assert saved['pid']['tau'] == .1  # tied AUROCs choose smallest pair
    assert saved['pid']['tau_a'] == .1
    target = make_run(tmp_path / 'target', 'test', 'target', ['x', 'y', 'z'])
    apply_selectors(target, artifact, tmp_path / 'apply')
    with (tmp_path / 'apply' / 'selector_scores.csv').open() as f:
        before = list(csv.DictReader(f))
    path = target / 'predictions.csv'
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row['gold'] = row['prediction']
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sync_labels(target, rows)
    apply_selectors(target, artifact, tmp_path / 'again')
    with (tmp_path / 'again' / 'selector_scores.csv').open() as f:
        after = list(csv.DictReader(f))
    for a, b in zip(before, after):
        assert {k: v for k, v in a.items() if k not in ('gold', 'correct')} == {
            k: v for k, v in b.items() if k not in ('gold', 'correct')}
    assert json.loads(artifact.read_text()) == saved


def test_pid_unavailable_keeps_baselines(tmp_path):
    root = make_run(tmp_path / 'run')
    path = root / 'predictions.csv'
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for row in rows[:4]:
        row['gold'] = row['prediction']
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    sync_labels(root, rows)
    fit_selectors(root, config(tmp_path), tmp_path / 'fit')
    artifact = json.loads((tmp_path / 'fit' / 'selectors.json').read_text())
    assert artifact['methods']['pid']['status'] == 'unavailable'
    assert artifact['methods']['margin']['status'] == 'available'


def test_mismatch_and_placeholder_config(tmp_path):
    root = make_run(tmp_path / 'run')
    fit_selectors(root, config(tmp_path), tmp_path / 'fit')
    meta = root / 'run.json'
    value = json.loads(meta.read_text())
    value['model']['image_processor'] = {'size': 999}
    save(meta, value)
    with pytest.raises(ValueError, match='mismatch'):
        apply_selectors(root, tmp_path / 'fit' / 'selectors.json', tmp_path / 'apply')
    with pytest.raises(ValueError, match='Config requires'):
        fit_selectors(root, 'examples/selectors/config.example.json', tmp_path / 'bad')


def test_calibration_labels_do_not_change_pid_fit(tmp_path):
    root = make_run(tmp_path / 'run')
    cfg = config(tmp_path)
    fit_selectors(root, cfg, tmp_path / 'first')
    path = root / 'predictions.csv'
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for row in rows[4:]:
        row['gold'] = row['prediction']
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    sync_labels(root, rows)
    fit_selectors(root, cfg, tmp_path / 'second')
    first = json.loads((tmp_path / 'first' / 'selectors.json').read_text())
    second = json.loads((tmp_path / 'second' / 'selectors.json').read_text())
    assert first['pid'] == second['pid']
    assert second['methods']['margin']['risk'] == 0


def test_cli_fit_apply(tmp_path, monkeypatch):
    from vlm_probe.cli import main

    root = make_run(tmp_path / 'run')
    cfg = config(tmp_path)
    monkeypatch.setattr('sys.argv', ['vlm-probe', 'fit-selectors', '--run', str(root),
                                    '--config', str(cfg), '--output', str(tmp_path / 'fit')])
    main()
    monkeypatch.setattr('sys.argv', ['vlm-probe', 'apply-selectors', '--run', str(root),
                                    '--artifact', str(tmp_path / 'fit' / 'selectors.json'),
                                    '--output', str(tmp_path / 'apply')])
    main()
    assert (tmp_path / 'apply' / 'metadata.json').exists()


def test_input_order_mismatch(tmp_path):
    root = make_run(tmp_path / 'run')
    path = root / 'run.json'
    provenance = json.loads(path.read_text())
    provenance['images'].reverse()
    save(path, provenance)
    with pytest.raises(ValueError, match='Image order mismatch'):
        load_run(root, 'en')


def test_agreement_counts_votes_for_final_prediction(tmp_path):
    root = make_run(tmp_path / 'run')
    with np.load(root / 'embeddings.npz') as f:
        image, text = f['image'], f['text']
    text[0] = text[0, ::-1]
    np.savez(root / 'embeddings.npz', image=image, text=text)
    with (root / 'predictions.csv').open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r['cosine_margin'] = 1 / np.sqrt(5)
    with (root / 'predictions.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    result = load_run(root, 'en')
    np.testing.assert_allclose(result['scores']['agreement'], 2 / 3)


def sync_labels(root, rows):
    path = root / 'run.json'
    info = json.loads(path.read_text())
    for image, row in zip(info['images'], rows):
        image['label'] = row['gold']
    save(path, info)
