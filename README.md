# VLM Cultural Reliability

**How reliable is confidence when moving between income groups on Dollar Street?**

The study evaluates two zero-shot vision–language models, CLIP ViT-L/14 and SigLIP 2 B/16. The main
question: when moving from images of high-income households to images of low-income households, how
does a confidence threshold chosen on the former behave, and how well does confidence still separate
correct from incorrect predictions?

## Study design

E1 uses the same images and the same candidate classes for two pretrained checkpoints. The Draft 2
cohort holds **5,210 images from 396 households** according to the metadata, before the image files
are checked and labels are audited. The high-income group is split by household for parameter
fitting, threshold selection and evaluation. The main comparison is **L1 against L4-test**.

- **Accuracy**: share of correct predictions over all images.
- **AUROC_f**: how well confidence ranks correct predictions above incorrect ones.
- **Risk and coverage**: error rate among the predictions kept, and the share of predictions kept.
  Together they show what happens when the same threshold is applied to another group.

E1 reports use a household bootstrap for uncertainty and check sensitivity to class composition and
to images whose label has several candidate classes.

## Status of the evidence

The repository keeps the exploratory Gate A runs, whose thresholds were chosen on European GeoDE
images. E1 uses thresholds from Dollar Street, runs end to end with `scripts/run_all.sh`, and is at
protocol Draft 2. Result folders hold tables and figures traceable to a run and a protocol version.

## E1 paper and reproduction

The IEEE paper is [`paper/e1-ieee/main.pdf`](paper/e1-ieee/main.pdf), with
[`supplement.pdf`](paper/e1-ieee/supplement.pdf).

Run the whole study, from downloading the data to the paper (E1 and concept frequency):

```bash
uv sync --locked --extra fetch --group concept
bash scripts/run_all.sh                 # or single stages: e1-data e1-cohort e1-embed e1-analyze
                                        #   cf-data cf-mapping cf-embed paper
```

Every stage checks its output against the files in the repository: cohort files and class mappings
byte for byte, embeddings and predictions within tolerance (other hardware cannot give the same
bits). The `paper` stage computes every number, table and figure from the two released runs and must
match the paper; it alone runs on a CPU in about 8 minutes:

```bash
bash scripts/run_all.sh paper
```

Environment variables (data folder, device, tokens) are listed at the top of
[`scripts/run_all.sh`](scripts/run_all.sh). The [reproduction guide](paper/e1-ieee/README.md#reproduction)
lists every step of `reproduce.sh`.

## Where to start

- [Demo](demo/README.md): open `demo/index.html` offline to move the threshold and see coverage and risk by income group.
- [Proposal v3, short version](docs/proposal/v3_brief.md): question, design and scope of the claims.
- [Experiment E1](experiments/e1_core/README.md): cohort, how to run it and how to read the output.
- [Results and reporting conventions](reports/README.md): tracing data, configuration and output.
- [Project documentation](docs/README.md): protocol, related work and technical notes.

## Languages

The repository is in English. Vietnamese remains only where it is data: the Vietnamese class names
(`vi` column of `protocol/dollarstreet/class_map.csv`) and prompt templates (`src/vlm_probe/prompts.py`)
used by the Vietnamese prompt condition.

## Licence

The code and documentation are under the [MIT licence](LICENSE). Data derived from Dollar Street
images (the released embeddings and the example images in
[`paper/e1-ieee/figures/fig_examples.png`](paper/e1-ieee/figures/fig_examples.png)) stay under the
licence of the Dollar Street images, not MIT; see
[`EMBEDDINGS.md`](outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/EMBEDDINGS.md).
Contributions: [`CONTRIBUTING.md`](CONTRIBUTING.md).
