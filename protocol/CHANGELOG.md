# Protocol changelog

Every change after the freeze is a variant that must be reported (proposal v3 §7).

## Draft 2, text revision — 03/12/2026

The `reason` column of `class_map.csv` was translated from Vietnamese to English. The decision
columns (`topic`, `class_id`, `en`, `vi`, `keep`) did not change, so the cohort, the prompts and every
result are unchanged. `protocol.json` → `class_map_revisions` records the SHA-256 of the earlier file
with the hash of its decision columns; `analyze` and `e1_cpu_verify.py` use it to accept the released
runs, which recorded the earlier hash (see the [README](README.md#hashes-and-revisions-of-the-class-map)).

## Draft 2 — 24/11/2026 (not frozen): following the Gate A rules

Reading the pilot code ([experiments/gate_a/](../experiments/gate_a/README.md)) showed that the
proposal used the rules below; the protocol adopts them so that L1–L4 mean what the proposal says.

| Decision | Draft 1 | Draft 2 (current) |
|---|---|---|
| Income levels | Household quartiles (101/100/101/101 households) | Fixed Gapminder cut-offs 60 / 240 / 960 USD/month → **38 / 99 / 118 / 148 households**, exactly the 38 L1 households of the proposal |
| L4 roles | 35 / 32 / 34 households | 50 / 48 / 50 households dev / calib / test (same shares and seed, stratified by region) |
| Image source | none | HF `iamshnoo/dollarstreet` @ `57026cad…`, original bytes; id, income and household match `images_v2.csv` |
| Class map | 221 topics, `keep` empty | 19 topics → 17 classes from Gate A's `DS_TOPIC_TO_CLASS` (the three light topics merged into `light_fixture`), en/vi names from `geode_labels.csv`. `keep=0`: the three mappings Gate A marked as doubtful (`dustbin`, `religious_building`, `backyard`) and every other topic (not audited) |

Recount of `images_v2.csv` with the manifest conditions (`type=image`, at least one topic with
`keep=1`, before checking downloaded files and the audit): **5,210 IDs / 396 households**. L1 has 415
images / 38 households, L4 has 2,061 images / 145 households, of which L4-test has 686 images / 48
households. The household counts in the “L4 roles” row above are the allocation before the topic
filter.

**Still a draft:** the class map has not been audited by two people (it copies the pilot's
decisions), image labels have not been audited, and the provisional Draft 1 values below have not
been confirmed by the team. Results on Draft 2 are exploratory.

## Draft 1 — 24/11/2026 (not frozen)

Provisional defaults set during the refactor so the pipeline runs; the team must confirm or change
them before tagging `protocol-v1`.

| Decision | Provisional value | Status |
|---|---|---|
| Household | the `place` column of `images_v2.csv` (one income and one country per place) | checked on the metadata: correct |
| Images | `type = image`; 6,598 video rows dropped | |
| L4 roles | dev 0.34 / calib 0.33 / test 0.33, stratified by `region`, seed 20261124 | provisional |
| Prompt pool | the 3 English templates of the old runner | provisional; fix the pool before the freeze |
| Scores | msp, entropy, margin, agreement, pid | as in the E1 proposal |
| Temperature | chosen on L4-dev by NLL, grid 0.25–8 | provisional |
| Thresholds | coverage 0.8; coverage 0.5; risk 0.2 (chosen on L4-calib) | provisional |
| Exclusions | `multi_topic` and `label_audit` (`exclude=1`) in the `audited` variant | as in the proposal |
| Class control | classes with ≥ 2 correct and ≥ 2 incorrect in both groups | provisional |
| Bootstrap | 2,000 household draws, seed 0 | provisional |

### Open questions

- Should the class map go beyond the 19 Gate A topics (the proposal asks for a topic→class audit
  before inference)? Extending it after seeing results is a variant that must be reported.
- Should there be a within-country control, and from what number of households?
