# Experiments

E1 is the main experiment of the Computer Vision project. Results in the repository are read by the
data source, cohort, checkpoint and protocol version of each run.

| Experiment | Question and status |
|---|---|
| [E1 · Dollar Street](e1_core/README.md) | Error ranking and threshold transfer between L4 and L1. Pipeline and analysis implemented; Draft 2 is exploratory. |
| [Gate A](gate_a/README.md) | Pilot with saved results. Its archived runs chose thresholds on European GeoDE images, a different threshold source from E1. |
| [E2 · Embedding geometry](e2_geometry/README.md) | Extension after E1: class separability and alignment. |
| [E3 · Labels and language](e3_semantic/README.md) | Extension after E1: class naming and prompts. |
| [Concept frequency](concept_frequency/README.md) | Pilot for the paper track after the course, with checkpoints and frequency tables that match the pretraining corpus. |

## Managing runs

Name runs `<config>__<dataset>__<pool>`, for example `siglip2_b16__dollarstreet__en3`. Each E1 run
holds one checkpoint and the whole fixed cohort. Keep full runs and analysis outputs in the data
store; keep tables, figures and provenance in [reports](../reports/README.md).

Read the [protocol](../protocol/README.md) before changing the class map, prompts, score or
threshold. Any change made after looking at the evaluation groups is recorded as a new exploratory
variant.
