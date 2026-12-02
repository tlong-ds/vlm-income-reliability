# Gate A — pilot 18–20/11/2026 (exploratory)

An as-is copy of Google Drive `vlm-data/` (24/11/2026): code, Colab notebooks, metadata of the
downloaded subset, GeoDE labels and results. The code is **not changed** to fit the new pipeline; this
is suggestive evidence. Images and embeddings are not copied (`results/pilot/emb/*.npz`, about 97 MB,
remain on Drive).

On 03/12/2026 the prose of this folder (this README, notebook text and comments, Vietnamese text in
the results) was translated into English. The code, numbers and data are unchanged; the Vietnamese
class names and prompt templates are the data of the Vietnamese prompt condition and stay as they
were.

The Drive copy of Gate A is now at `MyDrive/vlm-gate-a/`. To reproduce the pilot on Colab, use a copy
of the historical notebook and set `ROOT` to `/content/drive/MyDrive/vlm-gate-a`.

| Folder | Contents |
|---|---|
| `code/vlm_probe/` | Pilot code (unlike the current `src/vlm_probe/` package); `drive_pilot.py` holds the topic → class mapping and the income rule |
| `notebooks/` | `colab_download_to_drive.ipynb`, `colab_pilot.ipynb`, `colab_vi_source_accuracy.ipynb` (the Kaggle secret is read from Colab; no token in the files) |
| `data/dollarstreet/` | `pilot_subset.json` (source, revision, rules) and `meta/pilot_<topic>_NN.csv` (downloaded images) |
| `data/geode/`, `data/labels/` | GeoDE subset and en/vi class labels |
| `results/pilot/<model>_<time>/` | `report.md`, `summary.json`, `results.csv`, ... of each run |

## Pilot rules used (read from the code)

- **Images:** the Hugging Face re-host `iamshnoo/dollarstreet` @ `57026cadbdd851d02dd74361ca5ca176f9a57760`,
  original bytes. Checked: id, income and household match the official `images_v2.csv`.
- **Income levels:** fixed Gapminder cut-offs 60 / 240 / 960 USD/month (2 / 8 / 32 USD/day). Over the
  whole metadata this gives exactly the **38 L1 households** stated in the proposal, and 99 / 118 /
  148 households in L2–L4.
- **Classes:** 22 topics mapped one-to-one to GeoDE classes (`DS_TOPIC_TO_CLASS`; the three light
  topics merged into `light_fixture`). The final run drops three doubtful mappings: `trash_waste` →
  `dustbin`, `worship_places` → `religious_building`, `backyard` (`DS_EXCLUDE` in
  `colab_pilot.ipynb`).
- **Sampling:** at most 60 images per (class, level), seed 0; 2,754 Dollar Street images.
- **Threshold source:** the saved runs use European GeoDE as the source (image-level bootstrap CIs).
  The setting `SOURCE = 'DS:L4'` (fixed on 20/11) is in the notebook, but **no result folder in
  `results/pilot/` uses this source**; the proposal's figure of 22.8 percentage points could not be
  traced to a result file.

## What the current protocol takes from Gate A

The Gapminder income rule, the HF image source (pinned revision) and the class map of 19 topics / 17
classes (22 topics minus the three doubtful mappings) were copied into `protocol/dollarstreet/` as a
draft; see [protocol/CHANGELOG.md](../../protocol/CHANGELOG.md). Unlike the pilot: no cap of 60 images
per cell, household-level splits and bootstrap, and the threshold source is Dollar Street's own L4.

The source of `scripts/make_function_labels.py` (functional labels, E3) has still not been found; only
the `.pyc` remains.
