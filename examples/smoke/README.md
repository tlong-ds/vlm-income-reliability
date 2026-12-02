# Sample output (smoke)

Two real runs on the 20 official CIFAR-10 gallery images (10 classes), CPU, FP32. Only for
developing and checking the selector and analysis without downloading a model. **Not research
results**: the 20 images are fixed in advance, with no held-out split.

| Folder | Checkpoint | `logit_bias` |
|---|---|---|
| `clip_b32/` | `openai/clip-vit-base-patch32` | none |
| `siglip2_b16/` | `google/siglip2-base-patch16-224` | yes |

Each folder is a complete run: `embeddings.npz`, `run.json`, `predictions.csv`, `metrics.json`. No
images; image embeddings are derived vectors. The Vietnamese prompts in `run.json` are the `vi`
prompt condition.

```python
from vlm_probe import load_run

run = load_run("examples/smoke/siglip2_b16")
logits = run.logits(run.template_rows("en"))   # T x N x C; not calibrated probabilities
```

Made with `vlm-probe run --device cpu` (no `--cache-dir`) at the commit recorded in `run.json` →
`git`. Tests do not read this folder.
