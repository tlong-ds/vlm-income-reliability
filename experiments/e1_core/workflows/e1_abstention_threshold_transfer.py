"""Build Trang's threshold-transfer tables and report from E1 analysis outputs.

The script reads persisted ``fit.json``, ``gaps.csv``, ``summary.csv`` and
``groups.csv``. It does not refit a model or need a GPU.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


GRID = (0.5, 0.7, 0.9)
MODEL_LABELS = {
    "clip_l14__dollarstreet__en3": "CLIP ViT-L/14",
    "siglip2_b16__dollarstreet__en3": "SigLIP 2 B/16",
}


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[3]
    default_analysis = root / "results/e1/c9bdfa100011/kaggle-v4/analysis/paired-clip-siglip2"
    default_output = root / "reports/2026-12-01__exploratory__e1-rq4/analysis"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis-dir", type=Path, default=default_analysis)
    parser.add_argument("--out-dir", type=Path, default=default_output)
    return parser.parse_args()


def read_inputs(analysis_dir: Path) -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    with (analysis_dir / "fit.json").open(encoding="utf-8") as handle:
        fit = json.load(handle)
    gaps = pd.read_csv(analysis_dir / "gaps.csv")
    summary = pd.read_csv(analysis_dir / "summary.csv")
    groups = pd.read_csv(analysis_dir / "groups.csv")
    required = {
        "run", "variant", "analysis", "target", "source", "score", "metric",
        "target_value", "source_value", "delta", "ci_low", "ci_high",
        "valid_resamples",
    }
    missing = required - set(gaps.columns)
    if missing:
        raise ValueError(f"gaps.csv is missing columns: {sorted(missing)}")
    return fit, gaps, summary, groups


def model_order(fit: dict) -> list[str]:
    runs = list(fit["runs"])
    return sorted(runs, key=lambda run: (0 if "clip" in run else 1, run))


def one_row(frame: pd.DataFrame, **filters: object) -> pd.Series | None:
    selected = frame.copy()
    for key, value in filters.items():
        selected = selected[selected[key] == value]
    if len(selected) > 1:
        raise ValueError(f"Expected at most one row for {filters}, got {len(selected)}")
    return None if selected.empty else selected.iloc[0]


def threshold_table(fit: dict, gaps: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    for run in model_order(fit):
        threshold = fit["runs"][run]["variants"]["all"]["thresholds"]["msp"].get("coverage_0.8")
        base = {
            "model": MODEL_LABELS.get(run, run),
            "run": run,
            "variant": "all",
            "score": "msp",
            "threshold_coverage_target": 0.8,
            "threshold": threshold,
            "threshold_status": "defined" if threshold is not None else "undefined",
        }
        coverage = one_row(
            gaps,
            run=run, variant="all", analysis="pooled", target="L1", source="L4",
            score="msp", metric="coverage_0.8_coverage",
        )
        risk = one_row(
            gaps,
            run=run, variant="all", analysis="pooled", target="L1", source="L4",
            score="msp", metric="coverage_0.8_risk",
        )
        if coverage is None or risk is None or threshold is None:
            rows.append({**base, "status": "undefined"})
            continue
        rows.append({
            **base,
            "status": "ok",
            "l4test_coverage": coverage["source_value"],
            "l1_coverage": coverage["target_value"],
            "delta_coverage_l1_minus_l4test": coverage["delta"],
            "coverage_ci_low": coverage["ci_low"],
            "coverage_ci_high": coverage["ci_high"],
            "l4test_risk": risk["source_value"],
            "l1_risk": risk["target_value"],
            "delta_risk_l1_minus_l4test": risk["delta"],
            "risk_ci_low": risk["ci_low"],
            "risk_ci_high": risk["ci_high"],
            "valid_resamples": int(risk["valid_resamples"]),
        })
    return pd.DataFrame(rows)


def grid_table(summary: pd.DataFrame, fit: dict) -> pd.DataFrame:
    rows: list[dict] = []
    for run in model_order(fit):
        for group, display_group in (("L4", "L4-test"), ("L1", "L1")):
            for target in GRID:
                coverage = one_row(
                    summary, run=run, variant="all", group=group, score="msp",
                    metric=f"coverage_at_{target}",
                )
                risk = one_row(
                    summary, run=run, variant="all", group=group, score="msp",
                    metric=f"risk_at_{target}",
                )
                if coverage is None or risk is None:
                    raise ValueError(f"Missing summary rows for {run}, {group}, {target}")
                rows.append({
                    "model": MODEL_LABELS.get(run, run),
                    "run": run,
                    "group": display_group,
                    "target_coverage": target,
                    "actual_coverage": coverage["value"],
                    "coverage_ci_low": coverage["ci_low"],
                    "coverage_ci_high": coverage["ci_high"],
                    "risk": risk["value"],
                    "risk_ci_low": risk["ci_low"],
                    "risk_ci_high": risk["ci_high"],
                    "valid_resamples": int(risk["valid_resamples"]),
                })
    return pd.DataFrame(rows)


def accuracy_auroc_table(gaps: pd.DataFrame, fit: dict) -> pd.DataFrame:
    rows: list[dict] = []
    for run in model_order(fit):
        for metric in ("accuracy", "auroc_f"):
            row = one_row(
                gaps, run=run, variant="all", analysis="pooled", target="L1",
                source="L4", score="msp", metric=metric,
            )
            if row is None:
                raise ValueError(f"Missing {metric} gap for {run}")
            rows.append({
                "model": MODEL_LABELS.get(run, run),
                "run": run,
                "metric": metric,
                "l4test": row["source_value"],
                "l1": row["target_value"],
                "delta_l1_minus_l4test": row["delta"],
                "ci_low": row["ci_low"],
                "ci_high": row["ci_high"],
                "valid_resamples": int(row["valid_resamples"]),
            })
    return pd.DataFrame(rows)


def fmt(value: object, digits: int = 3) -> str:
    if value is None or pd.isna(value):
        return "không xác định"
    return f"{float(value):.{digits}f}"


def write_grid_plot(grid: pd.DataFrame, output: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True, constrained_layout=True)
    colors = {"L4-test": "#1f77b4", "L1": "#d62728"}
    for ax, (model, frame) in zip(axes, grid.groupby("model", sort=False)):
        for group, group_frame in frame.groupby("group", sort=False):
            group_frame = group_frame.sort_values("actual_coverage")
            ax.plot(group_frame["actual_coverage"], group_frame["risk"], "o-",
                    color=colors[group], label=group)
            ax.fill_between(
                group_frame["actual_coverage"], group_frame["risk_ci_low"],
                group_frame["risk_ci_high"], color=colors[group], alpha=0.10,
            )
        ax.set_title(model)
        ax.set_xlabel("Coverage thực đạt")
        ax.set_xlim(0.47, 0.92)
        ax.grid(alpha=0.25)
        ax.legend(frameon=False)
    axes[0].set_ylabel("Risk")
    fig.suptitle("MSP · all/pooled · các mốc coverage trong summary.csv")
    fig.savefig(output, dpi=180)
    plt.close(fig)


def write_report(output: Path, threshold: pd.DataFrame, grid: pd.DataFrame,
                 accuracy_auroc: pd.DataFrame, groups: pd.DataFrame,
                 source_plot: Path | None) -> None:
    lines = [
        "# E1 · Chuyển ngưỡng abstention (Trang)",
        "",
        "Báo cáo này được sinh từ `fit.json`, `gaps.csv`, `summary.csv` và `groups.csv` "
        "bằng `experiments/e1_core/workflows/e1_abstention_threshold_transfer.py`. Phân tích dùng `variant=all`, "
        "`analysis=pooled`, score MSP; ngưỡng được chọn ở L4-calib và áp dụng cố định khi đọc "
        "các dòng `coverage_0.8_*`.",
        "",
        "## Bảng chuyển ngưỡng",
        "",
        "| Model | Ngưỡng MSP | L4-test coverage | L1 coverage | Δ coverage | CI 95% của Δ coverage | L4-test risk | L1 risk | Δ risk | CI 95% của Δ risk | n bootstrap |",
        "|-|-:|-:|-:|-:|-|-:|-:|-:|-|-:|",
    ]
    for _, row in threshold.iterrows():
        if row.get("status") != "ok":
            lines.append(f"| {row['model']} | không xác định | không xác định | không xác định | không xác định | không xác định | không xác định | không xác định | không xác định | không xác định | - |")
            continue
        lines.append(
            f"| {row['model']} | {fmt(row['threshold'], 4)} | {fmt(row['l4test_coverage'])} | "
            f"{fmt(row['l1_coverage'])} | {fmt(row['delta_coverage_l1_minus_l4test'])} | "
            f"[{fmt(row['coverage_ci_low'])}, {fmt(row['coverage_ci_high'])}] | "
            f"{fmt(row['l4test_risk'])} | {fmt(row['l1_risk'])} | "
            f"{fmt(row['delta_risk_l1_minus_l4test'])} | "
            f"[{fmt(row['risk_ci_low'])}, {fmt(row['risk_ci_high'])}] | {int(row['valid_resamples'])} |"
        )

    valid = threshold[threshold.status == "ok"]
    lines += [
        "",
        "Coverage giảm mạnh khi chuyển ngưỡng nguồn từ L4-calib sang L1: "
        + "; ".join(
            f"{row['model']} từ {fmt(row['l4test_coverage'])} xuống {fmt(row['l1_coverage'])} "
            f"(Δ={fmt(row['delta_coverage_l1_minus_l4test'])}, CI [{fmt(row['coverage_ci_low'])}, {fmt(row['coverage_ci_high'])}])"
            for _, row in valid.iterrows()
        ) + ".",
        "Risk tăng trên L1 ở cùng ngưỡng: "
        + "; ".join(
            f"{row['model']} từ {fmt(row['l4test_risk'])} lên {fmt(row['l1_risk'])} "
            f"(Δ={fmt(row['delta_risk_l1_minus_l4test'])}, CI [{fmt(row['risk_ci_low'])}, {fmt(row['risk_ci_high'])}])"
            for _, row in valid.iterrows()
        ) + ".",
        "",
        "## So sánh tại coverage tương đương",
        "",
        "Bảng dưới hiển thị coverage thực đạt (có thể lệch nhẹ do cỡ mẫu hoặc đồng hạng) và risk "
        "ở các mốc yêu cầu 0,5; 0,7; 0,9.",
        "",
        "| Model | Mốc | L4-test coverage | L4-test risk | L1 coverage | L1 risk |",
        "|-|-:|-:|-:|-:|-:|",
    ]
    for model in grid["model"].drop_duplicates():
        for target in GRID:
            rows = grid[(grid.model == model) & (grid.target_coverage == target)].set_index("group")
            lines.append(
                f"| {model} | {target:.1f} | {fmt(rows.loc['L4-test', 'actual_coverage'])} | "
                f"{fmt(rows.loc['L4-test', 'risk'])} | {fmt(rows.loc['L1', 'actual_coverage'])} | "
                f"{fmt(rows.loc['L1', 'risk'])} |"
            )

    lines += [
        "",
        "![Risk tại các mốc coverage, MSP, all/pooled; dải màu là CI 95% theo hộ](risk_coverage_grid.png)",
        "",
        "## Đối chiếu accuracy và AUROC_f",
        "",
        "Ở `all/pooled`, accuracy và AUROC_f đều giảm ở L1 so với L4-test; đây là bối cảnh cần "
        "giữ khi diễn giải risk tăng, vì thay đổi risk không chỉ là thay đổi coverage.",
        "",
        "| Model | Metric | L4-test | L1 | Δ L1 − L4-test | CI 95% |",
        "|-|-|-:|-:|-:|-|",
    ]
    for _, row in accuracy_auroc.iterrows():
        lines.append(
            f"| {row['model']} | {row['metric']} | {fmt(row['l4test'])} | {fmt(row['l1'])} | "
            f"{fmt(row['delta_l1_minus_l4test'])} | [{fmt(row['ci_low'])}, {fmt(row['ci_high'])}] |"
        )

    support = groups[(groups.variant == "all") & (groups.group.isin(["L1", "L4"]))]
    support_bits = "; ".join(
        f"{MODEL_LABELS.get(run, run)}: L1 {int(support[(support.run == run) & (support.group == 'L1')].images.iloc[0])} ảnh, "
        f"L4-test {int(support[(support.run == run) & (support.group == 'L4')].images.iloc[0])} ảnh"
        for run in threshold.run
    )
    lines += [
        "",
        "## Giới hạn và nguồn hình",
        "",
        f"Support ảnh dùng trong bảng chính: {support_bits}. CI là bootstrap theo hộ với ngưỡng "
        "đã cố định; bất định của bước chọn ngưỡng không nằm trong CI.",
        "",
        "`risk_coverage.png` nguồn là hình của pipeline, gồm biến thể `audited` (lọc metadata) "
        "và các cohort L4, L1, L2, L3. Bảng chính ở trên vẫn giữ `variant=all` theo workflow.",
    ]
    if source_plot is not None:
        lines += ["", "![Risk–coverage nguồn](risk_coverage_source.png)"]
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    analysis_dir = args.analysis_dir.resolve()
    output = args.out_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    fit, gaps, summary, groups = read_inputs(analysis_dir)

    threshold = threshold_table(fit, gaps)
    grid = grid_table(summary, fit)
    crosscheck = accuracy_auroc_table(gaps, fit)

    threshold.to_csv(output / "01_threshold_transfer.csv", index=False, float_format="%.8f")
    grid.to_csv(output / "02_risk_coverage_grid.csv", index=False, float_format="%.8f")
    crosscheck.to_csv(output / "03_accuracy_auroc_crosscheck.csv", index=False, float_format="%.8f")
    threshold.to_markdown(output / "01_threshold_transfer.md", index=False, floatfmt=".4f")

    write_grid_plot(grid, output / "risk_coverage_grid.png")
    source_plot = analysis_dir / "risk_coverage.png"
    source_copy = None
    if source_plot.exists():
        source_copy = output / "risk_coverage_source.png"
        shutil.copy2(source_plot, source_copy)
    write_report(output, threshold, grid, crosscheck, groups, source_copy)

    print(f"Wrote Trang analysis to {output}")
    for path in sorted(output.iterdir()):
        print(path.name)


if __name__ == "__main__":
    main()
