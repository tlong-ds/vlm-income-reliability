# E1 embeddings: Dollar Street v4, CLIP ViT-L/14 and SigLIP 2 B/16

These are the frozen image and text embeddings behind every E1 number in the paper *Threshold Transfer and Error Ranking
in Zero-Shot Vision–Language Models across Household Income* and its supplement. No model was trained or fine-tuned.
Both checkpoints are public Hugging Face weights, pinned by revision and used as released. After encoding, `vlm-probe
analyze` fits a single temperature on the L4 development households and an abstention threshold on the L4 calibration
households.

They are published as assets of the GitHub release `e1-embeddings-v1`, which tags commit `c9bdfa1`, the code that
produced them. Each asset is the `embeddings.npz` of one run folder in
`outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs/<run>/`. The other three files of each run (`run.json`,
`predictions.csv`, `metrics.json`) are in git. Fetch the assets with `bash paper/e1-ieee/scripts/fetch_embeddings.sh`,
which also checks their SHA-256.

| Release asset | Checkpoint (Hugging Face id @ revision) | Made by | SHA-256 |
|---|---|---|---|
| `siglip2_b16__dollarstreet__en3.embeddings.npz` | `google/siglip2-base-patch16-224` @ `75de2d55ec2d0b4efc50b3e9ad70dba96a7b2fa2` | Kaggle notebook `ltl1603/dollar-street-e1`, version 4 | `78dee6737a84d38201b32c23925effa736809d3edfee6c29d8b4e4833ab29db6` |
| `clip_l14__dollarstreet__en3.embeddings.npz` | `openai/clip-vit-large-patch14` @ `32bd64288804d66eefd0ccbe215aa642df71cc41` | Kaggle notebook `ltl1603/dollar-street-e1-clip`, version 1 or 2 (both versions hold the same code) | `7218a3d065951816c85565d1f62decd02795c47cf4cf31dfc4c133de1b41611c` |

## How they were made

Both runs were made on a Kaggle GPU on 28 November 2026.

- **Images.** The input was MLCommons Dollar Street v4, attached on Kaggle as `mlcommons/the-dollar-street-dataset`
  version 4.
  - `images_v2.csv` has SHA-256 `8ad3e162b0d1ab97df65c7436dc5d4a0ccafdbd39b0137bb424851b017ef19b1`, the value
    `protocol/dollarstreet/protocol.json` requires.
  - The images are those with a topic kept by `protocol/dollarstreet/class_map.csv` (SHA-256 `e6735177…`, protocol
    Draft 2, `protocol.json` SHA-256 `d76427fb…`). That gives 5,210 ids.
  - Content duplicates were then removed, leaving 5,171 images: 12 repeated files and 27 ids whose identical files
    carried conflicting household or label metadata. The rule is `remove_duplicate_content` in
    `src/vlm_probe/datasets/dollarstreet.py`. `experiments/e1_core/workflows/e1_dedup_check.py` regenerates the
    exported `duplicate_content.csv` and `cohort_flow.json` byte for byte.
- **Code.** Kaggle received commit `c9bdfa1000118548b3d082773e0e705b2fa0c387` as a tar bundle with SHA-256
  `c2f612e6385adf347ce948a8c8d72fb2c447635e3bf399541efbb8b1f9bc860e`; its files are identical to that commit.
  - Command: `vlm-probe run --config configs/<model>.json --prompts protocol/prompts/dollarstreet.json --device cuda`,
    batch size 16.
  - Packages: torch 2.8.0, transformers 4.57.1, numpy 2.4.6, Pillow 12.3.0.
  - Before encoding, each run checked the model's own forward pass on 4 images against the embedding path (largest
    difference 1.8e-5 for SigLIP 2, 1.3e-5 for CLIP).
- **SigLIP 2.** Notebook `ltl1603/dollar-street-e1` version 4 selected the images, removed the duplicates and encoded
  them. Its outputs were saved as the Kaggle dataset `ltl1603/dollar-street-e1-siglip2-v4-artifacts`.
- **CLIP.** Notebook `ltl1603/dollar-street-e1-clip` replayed the 5,171 image ids of the SigLIP 2 run in the same
  order.
  - Before encoding, it checked the SigLIP 2 `run.json` (SHA-256 `ff611415…`) and every image's file hash, label and
    household against it.
  - Afterwards it asserted that images, classes and prompts were identical between the two runs.
  - Its outputs were saved as the Kaggle dataset `ltl1603/dollar-street-e1-clip-matched-artifacts`.
  - Kaggle keeps no logs for versions 1 and 2, so which of the two produced the file is not recorded.

The notebooks and the two Kaggle datasets are private. The `embeddings.npz` files in those datasets have the SHA-256
values in the table above. So do the copies analysed in this repository, as recorded in
`outputs/e1-cpu-verification/verification.json`.

## Format

Each file is a NumPy `.npz` with two float32 arrays, L2-normalised along the last axis:

- `image`, shape `[5171, 768]`: row *i* is image `run.json["images"][i]`.
- `text`, shape `[3, 17, 768]`: prompt template × class, in the order of `run.json["prompts"]` and
  `run.json["classes"]`. The three English templates are "a photo of a {label}.", "a picture of a {label}." and "an
  image of a {label}.".

Zero-shot logits are `logit_scale · cosine + logit_bias`, with both values taken from `run.json["model"]`. They are
100 with no bias for CLIP, and 112.669 and −16.772 for SigLIP 2. `vlm_probe.run.load_run` reads a run folder that holds
these files.

## Without this release

`bash scripts/run_all.sh e1-data e1-cohort e1-embed` rebuilds the embeddings from Dollar Street v4 and compares them
with these files (`experiments/e1_core/workflows/e1_compare_runs.py`). Expect differences only at floating-point level,
not bit-identical files. Re-encoding the prompts on a CPU differs from these files by at
most 1.3e-6.

## License and attribution

The embeddings are computed from Dollar Street images, which MLCommons distributes under CC BY-SA 4.0. They are shared
under the same license.

> W. Gaviria Rojas, S. Diamos, K. Kini, D. Kanter, V. Janapa Reddi and C. Coleman, "The Dollar Street Dataset: Images
> Representing the Geographic and Socioeconomic Diversity of the World," NeurIPS Datasets and Benchmarks Track, 2022.
> https://openreview.net/forum?id=qnfYsave0U4

The checkpoints belong to their authors (OpenAI CLIP; Google SigLIP 2) and are not redistributed here.
