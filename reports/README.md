# Results and reporting conventions

E1 results are published here as traceable tables, figures and descriptions. Saved results of the
pilot before E1 are in [Gate A](../experiments/gate_a/README.md).

## What each report needs

Use one folder `<YYYY-MM-DD>__<protocol-tag-or-exploratory>__<description>/` per analysis.

| Content | Purpose |
|---|---|
| Main table and risk–coverage figure | Accuracy, AUROC_f, risk and coverage, with the L1 − L4-test gap and household CIs |
| `gaps.csv`, `groups.csv`, `exclusions.csv` | Effect sizes, household counts, correct/incorrect counts and filtering scope |
| The original `fit.json` | Configuration, protocol hashes, thresholds, checkpoint versions and bootstrap |
| A short report | Audit scope, cohort, the variant behind each table or figure and links to the source run |

Keep images, caches, weights and embeddings in the data or run store. Links in a report must lead
to the folder holding the `run.json` and embeddings used. Captions name the variant: `all` or a
filtered one. [Reading the E1 output](../experiments/e1_core/README.md#reading-the-output-of-analyze).
