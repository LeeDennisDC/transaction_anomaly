"""Small reproducibility and plotting utilities, included for standalone use."""
import csv
import json
import platform
from pathlib import Path
from importlib.metadata import version
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def save_results(rows, output, config):
    output = Path(output)
    with (output / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for name in dict.fromkeys(row["model"] for row in rows):
        selected = [r for r in rows if r["model"] == name]
        summary[name] = {}
        for metric in rows[0]:
            if metric in ("model", "seed"):
                continue
            values = np.array([r[metric] for r in selected], dtype=float)
            if not np.isfinite(values).all():
                raise ValueError(f"Non-finite metric: {name}/{metric}")
            summary[name][metric] = {"mean": float(values.mean()), "std": float(values.std()), "n": len(values)}
    payload = {"config": config, "environment": {
        "python": platform.python_version(),
        **{package: version(package) for package in ("numpy", "scikit-learn", "matplotlib")}
    }, "summary": summary}
    (output / "summary.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    report = ["# 실행 결과", "", "자동 생성된 실행 수치입니다. 평균 ± 시드 간 표준편차(ddof=0)를 표시합니다.",
              "신뢰구간이나 유의성 검정 결과가 아닙니다.", "",
              "| 방법 | 지표 | 평균 | 표준편차 | 반복 수 |",
              "| --- | --- | ---: | ---: | ---: |"]
    for name, metrics in summary.items():
        for metric, stats in metrics.items():
            report.append(f"| {name} | {metric} | {stats['mean']:.6f} | {stats['std']:.6f} | {stats['n']} |")
    report.extend(["", "## 설정", "", "```json",
                   json.dumps(config, indent=2, ensure_ascii=False), "```", "",
                   "실험 방법과 한계는 [README](../README.md)를 확인하세요.", ""])
    (output / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Results saved to: {output.resolve()}")


def comparison_plot(rows, metric, path, title):
    names = list(dict.fromkeys(row["model"] for row in rows))
    values = [[r[metric] for r in rows if r["model"] == name] for name in names]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(names, [np.mean(v) for v in values], yerr=[np.std(v) for v in values], capsize=5)
    ax.set_ylabel(metric)
    ax.set_title(title)
    ax.tick_params(axis="x", labelsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
