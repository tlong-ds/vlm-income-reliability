"""Run names, model labels and default paths of the E1 study, shared by its analysis scripts.

The scripts in experiments/e1_core/workflows and paper/e1-ieee/scripts run from the repository root,
so the paths are relative to it. Shell scripts (paper/e1-ieee/scripts/reproduce.sh,
fetch_embeddings.sh) spell the same paths out; keep them in step with EXPORT.
"""
from pathlib import Path

# Kaggle v4 export of code commit c9bdfa1: cohort files, both runs and the paired analysis.
EXPORT = Path("outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4")
RUNS = EXPORT / "runs"
CLIP = "clip_l14__dollarstreet__en3"
SIGLIP = "siglip2_b16__dollarstreet__en3"
LABELS = {CLIP: "CLIP ViT-L/14", SIGLIP: "SigLIP 2 B/16"}
