# E3 — semantic diagnostic

Functional labels, paraphrases, a 2×2 of template × class name in English and Vietnamese, and
source-only image prototypes (proposal v3 §6). Compare only when the task and label mapping are
equivalent; report absolute L1/L4 risk, AUROC_f, accuracy and matched-coverage risk. A gap that
narrows because L4 gets worse is not mitigation; a target-supervised head is only an oracle.

Status: not started.

- Each label or prompt variant is **one prompt pool** in `protocol/prompts/` (plus the `vi` class
  names in `class_map.csv` if needed); `vlm-probe run --prompts <pool>` on the same manifest with
  the same `--cache-dir` does not encode the images again. `analyze` checks that a run used the
  protocol's pool, so each variant needs its own protocol folder or a `prompts` change recorded in
  the CHANGELOG.
- The old functional-label script (`scripts/make_function_labels.py`) has no source in git; see
  [gate_a/README.md](../gate_a/README.md).
