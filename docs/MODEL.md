# Checkpoints, confidence and outputs

## E1 checkpoints

| Checkpoint | ID | Config |
|---|---|---|
| CLIP ViT-L/14 | `openai/clip-vit-large-patch14` | [clip_l14.json](../configs/clip_l14.json) |
| SigLIP 2 B/16 | `google/siglip2-base-patch16-224` | [siglip2_b16.json](../configs/siglip2_b16.json) |

Both checkpoints use frozen pretrained weights, the same cohort, the same candidate classes and the
same English templates. Revisions are pinned in the config. The encoder uses each checkpoint's own
preprocessing and tokenizer. Each class has one ensemble embedding: the mean of its prompt
embeddings, L2-normalised.

## Confidence

Image and text embeddings are stored L2-normalised. Logits can be rebuilt from them:

```text
logits = logit_scale * cosine(image, text) + logit_bias
```

CLIP has a zero bias here. For each image the predicted label is the class with the largest
ensemble logit. The main E1 score is **MSP**, the largest softmax value of the ensemble logits after
dividing by a temperature fitted on L4-dev. SigLIP 2 is trained with a pairwise sigmoid loss on
image–text pairs; E1 uses the softmax to define the same score over the candidate classes. The
calibration of the score on the target group has to be assessed separately.

The other scores are negative entropy, the cosine margin between the two top classes, agreement
between templates, and PID. The formulas are in `src/vlm_probe/scores.py`.

## Output contract

| File | Contents |
|---|---|
| `embeddings.npz` | `image` is N × D. `text` is P × C × D; each of the P rows is one language and template pair. |
| `run.json` | Revision, logit coefficients, class and image order, labels, hashes, prompt pool, data source and the forward-pass check. |
| `predictions.csv` | One row per image and prompt condition, with the prediction, whether it is correct and the cosine margin. |
| `metrics.json` | Accuracy and macro F1 per condition. Language pairs are compared when the prompt pool has both conditions. |

Use `load_run` to keep the image, class and template order when reading the embeddings.

```python
from vlm_probe import load_run

run = load_run("examples/smoke/siglip2_b16")
logits = run.logits(run.template_rows("en"))
```

Every run checks the rebuilt logits against a forward pass on at most the first four images. The
output is written to a temporary `<output>.partial` folder and renamed when complete. Use a new
folder for each run.

## Image embedding cache

`--cache-dir` stores vectors by checkpoint revision and image SHA-256, written after each batch of
at most 512 new images. Reuse the cache to resume after a runtime is cut off. Use a new cache when
the preprocessing changes, and a separate cache for concurrent processes with the same checkpoint.
Text embeddings are computed for each run's prompt pool.
