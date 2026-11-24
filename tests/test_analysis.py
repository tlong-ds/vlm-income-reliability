"""E1 analysis on synthetic run folders (no model, no images)."""
import csv
import json

import numpy as np
import pytest

from vlm_probe.analysis import analyze

POOL = {"templates": {"en": ["a photo of a {label}.", "a {label}.", "an image of a {label}."]}}
CLASSES = ["bed", "stove", "toilet"]


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def households():
    """6 L1 targets, and L4 households split 4 dev / 4 calib / 4 test."""
    rows = [dict(household=f"poor{i}", country="X", region="af", income=50, level="L1",
                 role="target") for i in range(6)]
    for i, role in enumerate(["dev", "calib", "test"] * 4):
        rows.append(dict(household=f"rich{i}", country="Y", region="eu", income=5000,
                         level="L4", role=role))
    return rows


@pytest.fixture
def protocol(tmp_path):
    d = tmp_path / "protocol"
    d.mkdir()
    (tmp_path / "pool.json").write_text(json.dumps(POOL))
    spec = json.loads(open("protocol/dollarstreet/protocol.json").read())
    spec["prompts"] = "../pool.json"
    spec["analysis"].update(targets=["L1"], bootstrap=dict(resamples=25, seed=4),
                            class_control=dict(min_per_outcome=1))
    (d / "protocol.json").write_text(json.dumps(spec))
    write_csv(d / "households.csv", households())
    write_csv(d / "label_audit.csv", [dict(id="img3", exclude="1"), dict(id="img4", exclude="0")])
    return d


def make_run(root, seed, noise=None, pool=POOL, homes=None):
    """10 images per household; L1 images get noisier embeddings (more, less separable errors)."""
    rng = np.random.default_rng(seed)
    homes = homes or [h["household"] for h in households()]
    text = np.stack([np.eye(3, 6) + .05 * rng.normal(size=(3, 6))
                     for _ in pool["templates"]["en"]])
    images, vectors = [], []
    for h in homes:
        for j in range(10):
            label = (len(images) + j) % 3
            scale = (noise or {}).get(h[:4], .6 if h.startswith("poor") else .35)
            v = np.eye(3, 6)[label] + scale * rng.normal(size=6)
            vectors.append(v / np.linalg.norm(v))
            images.append(dict(id=f"img{len(images)}", label=CLASSES[label],
                               sha256=f"h{len(images)}", household=h,
                               multi_topic="1" if len(images) % 17 == 0 else "0"))
    text /= np.linalg.norm(text, axis=-1, keepdims=True)
    root.mkdir()
    np.savez(root / "embeddings.npz", image=np.array(vectors, np.float32),
             text=text.astype(np.float32))
    prompts = [dict(language="en", template=t, condition=f"en_t{i}", prompts=[])
               for i, t in enumerate(pool["templates"]["en"])]
    (root / "run.json").write_text(json.dumps(dict(
        model=dict(id="fake", revision="r", logit_scale=30., logit_bias=-2.),
        classes=CLASSES, images=images, prompts=prompts, prompt_pool=pool,
        data=dict(source=None))))
    return root


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def test_end_to_end_outputs_and_determinism(tmp_path, protocol):
    runs = [make_run(tmp_path / "clip", 0), make_run(tmp_path / "siglip", 0)]
    out = analyze(runs, protocol, tmp_path / "e1")
    assert sorted(p.name for p in out.iterdir()) == [
        "exclusions.csv", "fit.json", "gaps.csv", "groups.csv", "report.md",
        "risk_coverage.png", "summary.csv"]
    gaps = read(out / "gaps.csv")
    pooled = [g for g in gaps if g["analysis"] == "pooled" and g["metric"] == "auroc_f"]
    assert {(g["run"], g["variant"]) for g in pooled} == {
        (r, v) for r in ("clip", "siglip") for v in ("all", "audited")}
    assert {g["analysis"] for g in gaps} == {"pooled", "common_classes", "class_standardized"}
    assert all(g["variant"] == "audited" for g in gaps if g["analysis"] != "pooled")
    thresholds = {g["metric"] for g in gaps if g["metric"].endswith("_risk")}
    assert {"coverage_0.8_risk", "risk_0.2_risk"} <= thresholds
    groups = {(g["run"], g["variant"], g["group"]): g for g in read(out / "groups.csv")}
    assert groups["clip", "all", "L1"]["households"] == "6"
    assert groups["clip", "all", "L4"]["images"] == "40"
    assert int(groups["clip", "audited", "L1"]["images"]) < 60  # multi_topic + audit dropped
    excl = {r["level"]: r for r in read(out / "exclusions.csv")}
    assert excl["L1"]["label_audit"] == "1" and excl["L4"]["label_audit"] == "0"
    fit = json.loads((out / "fit.json").read_text())
    assert fit["runs"]["clip"]["variants"]["audited"]["temperature"] > 0
    assert "class_map.csv" not in fit["protocol"]["files"]  # none in this protocol folder
    assert "RQ1" in (out / "report.md").read_text()
    again = analyze(runs, protocol, tmp_path / "again")
    assert (again / "gaps.csv").read_text() == (out / "gaps.csv").read_text()
    with pytest.raises(FileExistsError):
        analyze(runs, protocol, tmp_path / "e1")


def test_noisier_targets_lower_target_accuracy(tmp_path, protocol):
    run = make_run(tmp_path / "run", 1, noise={"poor": 1.2, "rich": .3})
    out = analyze([run], protocol, tmp_path / "e1")
    row = next(g for g in read(out / "gaps.csv") if g["analysis"] == "pooled" and
               g["variant"] == "all" and g["score"] == "margin" and g["metric"] == "accuracy")
    assert float(row["delta"]) < 0


def test_protocol_mismatches_are_rejected(tmp_path, protocol):
    other = {"templates": {"en": ["{label}"]}}
    with pytest.raises(ValueError, match="prompt pool"):
        analyze([make_run(tmp_path / "a", 0, pool=other)], protocol, tmp_path / "x")
    with pytest.raises(ValueError, match="Households missing"):
        analyze([make_run(tmp_path / "b", 0, homes=["stranger"])], protocol, tmp_path / "x")
    first = make_run(tmp_path / "c", 0)
    fewer = make_run(tmp_path / "d", 0, homes=[h["household"] for h in households()][1:])
    with pytest.raises(ValueError, match="share images"):
        analyze([first, fewer], protocol, tmp_path / "x")


def test_cli_analyze(tmp_path, protocol, monkeypatch):
    from vlm_probe.cli import main

    run = make_run(tmp_path / "run", 2)
    monkeypatch.setattr("sys.argv", ["vlm-probe", "analyze", "--run", str(run), "--protocol",
                                     str(protocol), "--output", str(tmp_path / "out")])
    main()
    assert (tmp_path / "out" / "report.md").exists()
