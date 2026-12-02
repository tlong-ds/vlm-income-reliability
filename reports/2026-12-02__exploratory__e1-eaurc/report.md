# E1 · Separating the share due to accuracy from the share due to ranking (E-AURC)

> Answers the advisor's first priority: tell a failure of threshold transfer apart from a loss in confidence's
> ability to rank errors. Script: `experiments/e1_core/workflows/e1_eaurc.py`. The two Kaggle v4 runs, protocol
> Draft 2, variant `all`, MSP with the fitted temperature, pooled classes, 2,000-draw household bootstrap (seed 0).

## Decomposition

AURC is the area under the risk–coverage curve. For a group of images with a given error rate, the smallest possible
AURC (AURC\*) is reached when confidence ranks **every** correct prediction above every incorrect one. This value
depends only on the error rate. The remainder E-AURC = AURC − AURC\* (Geifman, Uziel and El-Yaniv, ICLR 2019) is the
share due to imperfect ranking. Hence:

ΔAURC (L1 − L4-test) = ΔAURC\* (change of the perfect-ranking baseline) + ΔE-AURC (change of the excess over it)

AURC uses the pipeline's definition (`vlm_probe.reliability.aurc`) and matches `gaps.csv`; AURC\* feeds a perfect
ordering, with no ties, into the same function.

## Results (L1 − L4-test)

| Model | AURC L4-test → L1 | ΔAURC | ΔAURC\* | ΔE-AURC | ΔE-AURC / ΔAURC |
|---|---|---|---|---|---|
| CLIP | 0.008 → 0.188 | +0.180 [0.144, 0.217] | +0.108 [0.084, 0.134] | +0.072 [0.054, 0.092] | **40%** [34%, 46%] |
| SigLIP 2 | 0.012 → 0.221 | +0.209 [0.170, 0.251] | +0.116 [0.091, 0.144] | +0.093 [0.069, 0.118] | **45%** [37%, 52%] |

By income level; each cell gives ΔE-AURC and its share of ΔAURC.

| | L3 | L2 | L1 |
|---|---|---|---|
| CLIP | +0.014 [0.009, 0.019]; 61% | +0.049 [0.038, 0.061]; 58% | +0.072; 40% |
| SigLIP 2 | +0.010 [0.001, 0.018]; 61% | +0.046 [0.032, 0.061]; 58% | +0.093; 45% |

Full table: `eaurc.csv`.

## Reading the results

- **Both parts have CIs above 0.** On L1, 55–60% of the rise in AURC corresponds to the rise of the perfect-ranking
  baseline and 40–45% to the rise of E-AURC. The direct evidence of a worse ranking comes from ΔAUROC_f.
- **On L2 and L3, ΔE-AURC is about 60% of ΔAURC** under the same descriptive decomposition.
- **Caveat.** E-AURC also grows when the number of errors grows, even at the same ranking quality (with a random
  ordering, E-AURC = error rate − AURC\*). So this is a descriptive decomposition, not a causal attribution. A side
  check: dividing E-AURC by its value under a random ordering, L1 is still 3.5 times further from the perfect ordering
  than L4-test with CLIP (0.24 against 0.068) and 2.9 times with SigLIP 2 (0.31 against 0.11). This agrees with
  ΔAUROC_f.
