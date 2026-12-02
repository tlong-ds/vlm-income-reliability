"""Regression tests for the Hoà E1 sensitivity workflow."""

import csv
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "experiments" / "e1_core" / "workflows" / "sensitivity_analysis.py"
EXPORT = ROOT / "outputs" / "kaggle-e1-clip-saved" / "e1" / "c9bdfa100011" / "kaggle-v4"
ANALYSIS = EXPORT / "analysis" / "paired-clip-siglip2"
CLIP_RUN = EXPORT / "runs" / "clip_l14__dollarstreet__en3"
SIGLIP_RUN = EXPORT / "runs" / "siglip2_b16__dollarstreet__en3"
REPORTED = ROOT / "reports" / "2026-11-30__exploratory__e1-rq3" / "analysis"
TABLES = [
    "01_cohort_reconciliation.csv",
    "02_dedup_by_group.csv",
    "03_composition_by_group.csv",
    "04_sensitivity_auroc_f_L1.csv",
    "04_sensitivity_auroc_f_all_targets.csv",
    "05_filter_effect.csv",
    "06_class_support_audited.csv",
    "06_class_support_long.csv",
    "07_recompute_check.csv",
]


@pytest.mark.integration
def test_sensitivity_workflow_outputs_are_reproducible(tmp_path):
    # Embeddings and the Dollar Street metadata are not in git (see paper/e1-ieee/README.md).
    required = [
        ROOT / "cohort_pre_dedup.csv",
        ANALYSIS / "groups.csv",
        ANALYSIS / "gaps.csv",
        ANALYSIS / "exclusions.csv",
        ANALYSIS / "fit.json",
        EXPORT / "duplicate_content.csv",
        EXPORT / "cohort_flow.json",
        ROOT / "data" / "raw" / "dollarstreet" / "images_v2.csv",
        ROOT / "protocol" / "dollarstreet" / "class_map.csv",
        ROOT / "protocol" / "dollarstreet" / "households.csv",
        CLIP_RUN / "embeddings.npz",
        SIGLIP_RUN / "embeddings.npz",
    ]
    if not all(path.exists() for path in required):
        pytest.skip("E1 result artefacts are not available")

    out = tmp_path / "analysis"
    subprocess.run(
        [sys.executable, str(SCRIPT), "--out-dir", str(out)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    expected = [*TABLES, "sensitivity_E1.xlsx", "sensitivity_summary.png"]
    assert all((out / name).exists() for name in expected)
    for name in TABLES:  # the reported RQ3 tables are reproduced byte for byte
        assert (out / name).read_bytes() == (REPORTED / name).read_bytes(), name

    with (out / "01_cohort_reconciliation.csv").open(newline="", encoding="utf-8") as f:
        assert next(csv.reader(f)) == ["metric", "value"]

    with (out / "04_sensitivity_auroc_f_L1.csv").open(newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    assert {"run", "variant", "analysis", "delta", "valid_resamples"} <= set(header)

    from openpyxl import load_workbook

    workbook = load_workbook(out / "sensitivity_E1.xlsx", read_only=True)
    assert workbook.sheetnames == [
        "1_Cohort_Reconciliation",
        "2_Dedup_By_Group",
        "3_Composition",
        "4_AUROC_F_Sensitivity_L1",
        "5_Filter_Effect",
        "6_Class_Support_L1_L4test",
        "7_Sensitivity_L1_L2_L3",
        "8_Recompute_Check",
    ]
