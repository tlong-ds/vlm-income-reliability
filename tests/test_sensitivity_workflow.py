"""Regression tests for the Hoà E1 sensitivity workflow."""

import csv
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "experiments" / "e1_core" / "workflows" / "sensitivity_analysis.py"
CLIP_RUN = ROOT / "clip_l14__dollarstreet__en3"
SIGLIP_RUN = ROOT / "siglip2_b16__dollarstreet__en3"


@pytest.mark.integration
def test_sensitivity_workflow_outputs_are_reproducible(tmp_path):
    required = [
        ROOT / "cohort_pre_dedup.csv",
        ROOT / "groups.csv",
        ROOT / "gaps.csv",
        ROOT / "exclusions.csv",
        ROOT / "fit.json",
        ROOT / "duplicate_content.csv",
        ROOT / "cohort_flow.json",
        ROOT / "images_v2.csv",
        ROOT / "protocol" / "dollarstreet" / "class_map.csv",
        ROOT / "protocol" / "dollarstreet" / "households.csv",
        CLIP_RUN / "run.json",
        SIGLIP_RUN / "run.json",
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

    expected = [
        "01_cohort_reconciliation.csv",
        "02_dedup_by_group.csv",
        "03_composition_by_group.csv",
        "04_sensitivity_auroc_f_L1.csv",
        "05_filter_effect.csv",
        "06_class_support_audited.csv",
        "07_recompute_check.csv",
        "sensitivity_E1.xlsx",
        "sensitivity_summary.png",
    ]
    assert all((out / name).exists() for name in expected)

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
