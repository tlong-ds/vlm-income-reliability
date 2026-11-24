"""End-to-end `run` + `load_run` with a fake encoder (no model weights needed)."""
import csv
import json

import numpy as np
import pytest
from PIL import Image

import vlm_probe.model
import vlm_probe.run
from vlm_probe import load_run
from vlm_probe.data import sha256
from vlm_probe.run import run

SCALE, BIAS = 50.0, -3.0


def unit(keys):
    v = np.stack([np.random.default_rng(abs(hash(str(k))) % 2**32).normal(size=8) for k in keys])
    return (v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float32)


class FakeEncoder:
    family, logit_scale, logit_bias = "fake", SCALE, BIAS
    resolved_revision, image_processor = "fake-revision", {}
    encoded = []        # every image path encoded, across instances
    crash_after = None  # simulate a runtime disconnect after this many image batches

    def __init__(self, model_id, revision, device):
        pass

    def encode_images(self, paths, batch_size):
        if FakeEncoder.crash_after == 0:
            raise RuntimeError("disconnected")
        if FakeEncoder.crash_after:
            FakeEncoder.crash_after -= 1
        FakeEncoder.encoded += [str(p) for p in paths]
        return unit(paths)

    def encode_texts(self, texts):
        return unit(texts)

    def logits(self, paths, texts):
        return SCALE * unit(paths) @ unit(texts).T + BIAS


@pytest.fixture
def dataset(tmp_path, monkeypatch):
    monkeypatch.setattr(vlm_probe.model, "Encoder", FakeEncoder)
    FakeEncoder.encoded, FakeEncoder.crash_after = [], None
    classes = [dict(id="cat", en="cat", vi="mèo"), dict(id="dog", en="dog", vi="chó"),
               dict(id="pho", en="pho", vi="phở")]
    (tmp_path / "classes.json").write_text(json.dumps(classes, ensure_ascii=False))
    rows = []
    for i, label in enumerate(["cat", "dog", "pho", "cat", "dog"]):
        Image.new("RGB", (8, 8), (40 * i, 0, 0)).save(tmp_path / f"{i}.png")
        rows.append(dict(id=f"s{i}", image=f"{i}.png", label=label, split="dev",
                         sha256=sha256(tmp_path / f"{i}.png"), domain="food" if i == 2 else "x"))
    with (tmp_path / "manifest.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (tmp_path / "config.json").write_text('{"model_id": "org/fake", "revision": "abc"}')
    return tmp_path


def go(d, out="out", **kw):
    return run(d / "config.json", d / "manifest.csv", d / out, device="cpu", **kw)


def test_run_writes_a_loadable_folder(dataset):
    r = load_run(go(dataset))
    assert sorted(p.name for p in r.path.iterdir()) == [
        "embeddings.npz", "metrics.json", "predictions.csv", "run.json"]
    assert r.image_ids == ["s0", "s1", "s2", "s3", "s4"]
    assert r.labels.tolist() == [0, 1, 2, 0, 1]
    assert r.text_emb.shape == (9, 3, 8) and len(r.template_rows("vi")) == 3
    assert r.extra == {"split": ["dev"] * 5, "domain": ["x", "x", "food", "x", "x"]}
    # Logits rebuilt from the saved embeddings equal the (fake) model's forward pass.
    paths = [dataset.resolve() / f"{i}.png" for i in range(5)]
    forward = FakeEncoder.logits(None, paths, r.prompts[0]["prompts"])
    np.testing.assert_allclose(r.logits([0])[0], forward, atol=1e-4)
    with (r.path / "predictions.csv").open() as f:
        table = list(csv.DictReader(f))
    assert len(table) == 5 * 12 and table[0]["domain"] == "x"


def test_prompt_pool_file_and_split_filter(dataset):
    pool = dataset / "pool.json"
    pool.write_text(json.dumps({"templates": {"en": ["a photo of a {label}.", "{label}"]}}))
    r = load_run(go(dataset, prompts_file=pool))
    assert r.text_emb.shape == (2, 3, 8) and r.info["prompt_pool"]["templates"]["en"][1] == "{label}"
    with (r.path / "predictions.csv").open() as f:
        assert {row["condition"] for row in csv.DictReader(f)} == {"en_t0", "en_t1", "en_ensemble"}
    assert json.loads((r.path / "metrics.json").read_text())["paired_b_minus_a"] == {}
    with pytest.raises(ValueError, match="split=test"):
        go(dataset, "none", split="test")


def test_refuses_overwrite_and_leaves_no_folder_on_crash(dataset):
    go(dataset)
    with pytest.raises(FileExistsError):
        go(dataset)
    FakeEncoder.crash_after = 0
    with pytest.raises(RuntimeError):
        go(dataset, "crashed")
    assert not (dataset / "crashed").exists()


def test_cache_resumes_after_crash(dataset, monkeypatch):
    monkeypatch.setattr(vlm_probe.run, "CACHE_CHUNK", 2)
    cache = dataset / "cache"
    FakeEncoder.crash_after = 1  # first chunk of 2 images is saved, then the run dies
    with pytest.raises(RuntimeError):
        go(dataset, "a", cache_dir=cache)
    FakeEncoder.encoded, FakeEncoder.crash_after = [], None
    first = load_run(go(dataset, "b", cache_dir=cache))
    assert len(FakeEncoder.encoded) == 3  # only the images not cached yet
    FakeEncoder.encoded = []
    second = load_run(go(dataset, "c", cache_dir=cache))
    assert FakeEncoder.encoded == []
    np.testing.assert_array_equal(first.image_emb, second.image_emb)


def test_model_to_transfer_report(dataset):
    from vlm_probe.selectors import apply_selectors, fit_selectors
    from vlm_probe.selective_metrics import evaluate_transfer

    d = dataset
    for j, domain in enumerate(('dev', 'source', 'target')):
        rows = []
        for i in range(5):
            name = f'{domain}-{i}.png'
            Image.new('RGB', (8, 8), (i * 30, j * 60, 90)).save(d / name)
            rows.append(dict(id=f'{domain}-{i}', image=name, label='cat',
                             split='dev' if domain == 'dev' else 'test',
                             sha256=sha256(d / name), domain='source' if j < 2 else 'target',
                             dev_role='fit' if i < 2 else 'calibration'))
        manifest = d / f'{domain}.csv'
        with manifest.open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        run(d / 'config.json', manifest, d / domain,
            split='dev' if j == 0 else 'test', device='cpu')
    cfg = d / 'selector.json'
    cfg.write_text(json.dumps(dict(language='en', target_risk=1., tau_grid=[1.], tau_a_grid=[1.])))
    fit_selectors(d / 'dev', cfg, d / 'fit')
    for domain in ('source', 'target'):
        apply_selectors(d / domain, d / 'fit' / 'selectors.json', d / (domain + '-scores'))
    cfg.write_text(json.dumps(dict(coverage_grid=[.5, 1], bootstrap_resamples=5,
                                   bootstrap_seed=9)))
    evaluate_transfer(d / 'source-scores', d / 'target-scores', cfg, d / 'report')
    assert (d / 'report' / 'threshold_transfer.png').exists()
