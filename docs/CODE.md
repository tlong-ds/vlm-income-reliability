# Code and quick checks

`src/vlm_probe/` has two steps. The encoder turns images and text into embeddings with a pinned
checkpoint. The E1 analysis then runs on a CPU from those embeddings, with the run's metadata and
protocol.

## Installation and checks

Needs Python 3.11 or 3.12 and `uv`. Run from the repository root.

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked ruff check .
```

To try inference on a CPU, build the demo data and run CLIP B/32. The first run downloads 20
CIFAR-10 gallery images and the checkpoint. To check reading the output with embeddings already in
Git, use the [sample smoke runs](../examples/smoke/README.md).

```bash
uv run --locked vlm-probe prepare-demo --output outputs/smoke-data
uv run --locked vlm-probe run --config configs/clip_b32.json \
  --manifest outputs/smoke-data/manifest.csv --output outputs/clip-smoke --device cpu
```

## Processing steps

| Step | Module | Role |
|---|---|---|
| Image selection | `datasets/dollarstreet.py`, `data.py` | Apply the class map, build and check the manifest, record IDs and image hashes |
| Encoding | `model.py`, `prompts.py`, `run.py` | Load the checkpoint, normalise embeddings, check logits against a forward pass and save the run |
| Confidence | `scores.py` | Build per-language ensembles from embeddings, fit parameters on L4-dev |
| Evaluation | `analysis.py`, `reliability.py`, `bootstrap.py` | Choose thresholds on L4-calib, compute group metrics, household-level confidence intervals |
| Command line | `cli.py` | The `vlm-probe` entry point for data preparation, inference and analysis |
| Fetching data | `fetch.py` | `vlm-probe fetch`: Dollar Street, concept-frequency counts, ImageNet val and Let It Wag! at pinned revisions |
| E1 constants | `e1.py` | Run names, model labels and the path of the Kaggle v4 export for the E1 analysis scripts |

A run takes every manifest row by default. `--split` applies only to manifests with a split column.
Dollar Street household roles are joined in the `analyze` step. The joint analysis of the two
checkpoints uses the same image IDs, class IDs, households and exclusion decisions.

[Experiment E1](../experiments/e1_core/README.md) has the Dollar Street commands.
[Models and outputs](MODEL.md) explains how to read and check a run.
