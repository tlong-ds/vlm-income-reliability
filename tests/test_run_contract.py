"""Output contract of `vlm-probe run`, checked with a fake encoder (no weights needed)."""
import csv
import json
from argparse import Namespace

import numpy as np
import pytest
from PIL import Image

import vlm_probe.model
from vlm_probe.cli import run
from vlm_probe.data import sha256
from vlm_probe.run_io import load_run

DIM, SCALE, BIAS = 8, 50.0, -3.0


class FakeEncoder:
    encoded_images = []  # every image path passed to images(), across instances
    fail_after_calls = None

    def __init__(self, config, device):
        self.revision, self.logit_scale, self.logit_bias = config["revision"], SCALE, BIAS

    def namespace(self, kind):
        return {"kind": kind, "revision": self.revision}

    def meta(self):
        return {"family": "fake", "logit_scale": SCALE, "logit_bias": BIAS}

    @staticmethod
    def _unit(keys):
        vectors = np.stack([np.random.default_rng(abs(hash(str(k))) % 2**32).normal(size=DIM)
                            for k in keys]).astype(np.float32)
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def images(self, paths, batch_size):
        if self.fail_after_calls is not None:
            if self.fail_after_calls == 0:
                raise RuntimeError("simulated runtime disconnect")
            FakeEncoder.fail_after_calls -= 1
        FakeEncoder.encoded_images += [str(p) for p in paths]
        return self._unit(paths)

    def token_lengths(self, texts):
        return [len(t) for t in texts]

    def texts(self, texts, batch_size):
        return self._unit(texts)

    def forward_logits(self, paths, texts):
        return SCALE * self._unit(paths) @ self._unit(texts).T + BIAS


def make_dataset(tmp_path, extra=None):
    classes = [dict(id='cat', en='cat', vi='mèo'), dict(id='dog', en='dog', vi='chó'),
               dict(id='pho', en='pho', vi='phở')]
    (tmp_path / 'classes.json').write_text(json.dumps(classes, ensure_ascii=False))
    rows = []
    for i, label in enumerate(['cat', 'dog', 'pho', 'cat', 'dog']):
        name = f'{i}.png'
        Image.new('RGB', (8, 8), (40 * i, 0, 0)).save(tmp_path / name)
        rows.append(dict(id=f's{i}', image=name, label=label, split='dev',
                         sha256=sha256(tmp_path / name), **(extra or {})))
    with (tmp_path / 'manifest.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (tmp_path / 'config.json').write_text('{"model_id": "fake", "revision": "fake"}')
    return classes, rows


def args(tmp_path, out='out', cache_dir=None, cache_chunk=512):
    return Namespace(config=str(tmp_path / 'config.json'),
                     manifest=str(tmp_path / 'manifest.csv'), output=str(tmp_path / out),
                     split='dev', device='cpu', batch_size=2, seed=0,
                     cache_dir=cache_dir, cache_chunk=cache_chunk)


@pytest.fixture(autouse=True)
def fake_encoder(monkeypatch):
    monkeypatch.setattr(vlm_probe.model, 'Encoder', FakeEncoder)
    monkeypatch.setattr(FakeEncoder, 'encoded_images', [])
    monkeypatch.setattr(FakeEncoder, 'fail_after_calls', None)


def test_exported_embeddings_reproduce_scores_and_logits(tmp_path):
    classes, _ = make_dataset(tmp_path, extra={'domain': 'source'})
    run(args(tmp_path))
    out = tmp_path / 'out'
    assert json.loads((out / 'status.json').read_text())['state'] == 'complete'
    image = np.load(out / 'image_embeddings.npy')
    text = np.load(out / 'text_embeddings.npy')
    index = json.loads((out / 'text_index.json').read_text())
    meta = json.loads((out / 'model_meta.json').read_text())
    scores = np.load(out / 'scores.npz')
    prompts = json.loads((out / 'prompts.json').read_text())['conditions']

    assert text.shape == (9, len(classes), DIM)
    assert index['class_order'] == [c['id'] for c in classes]
    for row in index['rows']:
        # Each row is exactly the single-template condition it names.
        assert prompts[row['condition']] == [row['prompts']]
        np.testing.assert_allclose(scores[row['condition']], image @ text[row['row']].T,
                                   atol=1e-6)
    for lang in ('en', 'vi', 'vi_nodiac'):
        rows = [r['row'] for r in index['rows'] if r['language'] == lang]
        proto = text[rows].mean(axis=0)
        proto /= np.linalg.norm(proto, axis=-1, keepdims=True)
        np.testing.assert_allclose(scores[f'{lang}_ensemble'], image @ proto.T, atol=1e-6)

    assert meta['logit_scale'] == SCALE and meta['logit_bias'] == BIAS
    assert meta['embedding_dim'] == DIM
    assert meta['forward_check']['max_abs_diff'] < 1e-4


def test_manifest_extra_columns_reach_predictions(tmp_path):
    make_dataset(tmp_path, extra={'domain': 'target'})
    run(args(tmp_path))
    with (tmp_path / 'out' / 'predictions.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert rows and all(r['domain'] == 'target' for r in rows)


def test_manifest_column_clash_is_rejected(tmp_path):
    make_dataset(tmp_path, extra={'correct': '1'})
    with pytest.raises(ValueError, match='clash'):
        run(args(tmp_path))


def test_mismatched_scalars_fail_the_run(tmp_path, monkeypatch):
    make_dataset(tmp_path)
    monkeypatch.setattr(FakeEncoder, 'forward_logits',
                        lambda self, paths, texts: SCALE * self._unit(paths) @ self._unit(texts).T)
    with pytest.raises(RuntimeError, match='forward pass'):
        run(args(tmp_path))


OUTPUT_FILES = ('image_embeddings.npy', 'text_embeddings.npy')


def test_cache_reuse_gives_identical_outputs_without_reencoding(tmp_path):
    make_dataset(tmp_path)
    cache = str(tmp_path / 'cache')
    run(args(tmp_path, 'plain'))
    run(args(tmp_path, 'first', cache))
    FakeEncoder.encoded_images.clear()
    run(args(tmp_path, 'second', cache))
    assert FakeEncoder.encoded_images == []
    stats = json.loads((tmp_path / 'second' / 'provenance.json').read_text())['embedding_cache']
    assert stats['image']['hits'] == 5 and stats['image']['encoded'] == 0
    assert stats['text']['encoded'] == 0
    for name in OUTPUT_FILES:
        reference = np.load(tmp_path / 'plain' / name)
        for out in ('first', 'second'):
            np.testing.assert_array_equal(np.load(tmp_path / out / name), reference)
    plain, second = (np.load(tmp_path / d / 'scores.npz') for d in ('plain', 'second'))
    for key in plain:
        np.testing.assert_array_equal(plain[key], second[key])


def test_interrupted_run_resumes_from_completed_chunks(tmp_path):
    make_dataset(tmp_path)
    cache = str(tmp_path / 'cache')
    FakeEncoder.fail_after_calls = 1  # first chunk of 2 images succeeds, then crash
    with pytest.raises(RuntimeError, match='disconnect'):
        run(args(tmp_path, 'crashed', cache, cache_chunk=2))
    assert json.loads((tmp_path / 'crashed' / 'status.json').read_text())['state'] == 'running'
    FakeEncoder.fail_after_calls = None
    FakeEncoder.encoded_images.clear()
    run(args(tmp_path, 'resumed', cache, cache_chunk=2))
    assert len(FakeEncoder.encoded_images) == 3
    stats = json.loads((tmp_path / 'resumed' / 'provenance.json').read_text())['embedding_cache']
    assert stats['image'] | {'namespace': None} == {'namespace': None, 'hits': 2, 'encoded': 3}


def test_changed_revision_or_image_invalidates_cache(tmp_path):
    _, rows = make_dataset(tmp_path)
    cache = str(tmp_path / 'cache')
    run(args(tmp_path, 'first', cache))
    (tmp_path / 'config.json').write_text('{"model_id": "fake", "revision": "other"}')
    FakeEncoder.encoded_images.clear()
    run(args(tmp_path, 'new-revision', cache))
    assert len(FakeEncoder.encoded_images) == 5

    # Same path, new pixels: the manifest hash changes, so only that image is re-encoded.
    Image.new('RGB', (8, 8), 'white').save(tmp_path / rows[0]['image'])
    rows[0]['sha256'] = sha256(tmp_path / rows[0]['image'])
    with (tmp_path / 'manifest.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    FakeEncoder.encoded_images.clear()
    run(args(tmp_path, 'new-image', cache))
    assert FakeEncoder.encoded_images == [str(tmp_path / rows[0]['image'])]


def test_load_run_matches_cli_outputs(tmp_path):
    classes, rows = make_dataset(tmp_path, extra={'domain': 'source'})
    run(args(tmp_path))
    loaded = load_run(tmp_path / 'out')
    assert loaded.image_ids == [r['id'] for r in rows]
    assert loaded.class_ids == [c['id'] for c in classes]
    assert [loaded.class_ids[i] for i in loaded.labels] == [r['label'] for r in rows]
    assert loaded.extra == {'domain': ['source'] * 5}
    assert loaded.template_rows('vi') == [3, 4, 5]
    expected = SCALE * loaded.image_emb @ loaded.text_emb[4].T + BIAS
    np.testing.assert_allclose(loaded.logits([4])[0], expected, atol=1e-5)
    assert loaded.logits().shape == (9, 5, 3)
    scores = np.load(tmp_path / 'out' / 'scores.npz')['en_t0']
    np.testing.assert_array_equal(loaded.logits([0])[0].argmax(1), scores.argmax(1))


def test_load_run_rejects_incomplete_or_inconsistent_runs(tmp_path):
    make_dataset(tmp_path)
    run(args(tmp_path))
    out = tmp_path / 'out'
    np.save(out / 'text_embeddings.npy', np.load(out / 'text_embeddings.npy')[:, :2])
    with pytest.raises(ValueError, match='Shape mismatch'):
        load_run(out)
    (out / 'status.json').write_text('{"state": "running"}')
    with pytest.raises(ValueError, match='not complete'):
        load_run(out)
