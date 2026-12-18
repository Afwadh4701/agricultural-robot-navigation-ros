#!/usr/bin/env python3

import os
import csv
import matplotlib.pyplot as plt

ANALYSIS_DIR = os.path.expanduser("~/thesis_data/scenario3_official_v1/safety_supervisor/analysis")
PLOT_DIR = os.path.join(ANALYSIS_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

CSV_PATH = os.path.join(ANALYSIS_DIR, "scenario3_dwa_baseline_vs_supervisor_comparison.csv")


def read_rows(path):
    with open(path, "r") as f:
        return list(csv.DictReader(f))


def to_float(row, key):
    return float(row[key])


def grouped_bar(rows, baseline_key, supervisor_key, ylabel, title, filename):
    labels = [r["Experiment"].replace(" ", "\n") for r in rows]
    baseline = [to_float(r, baseline_key) for r in rows]
    supervisor = [to_float(r, supervisor_key) for r in rows]

    x = list(range(len(rows)))
    width = 0.35

    plt.figure(figsize=(9, 5))
    plt.bar([i - width / 2 for i in x], baseline, width, label="Baseline DWA")
    plt.bar([i + width / 2 for i in x], supervisor, width, label="DWA + Supervisor")
    plt.xticks(x, labels)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.tight_layout()

    out = os.path.join(PLOT_DIR, filename)
    plt.savefig(out, dpi=300)
    plt.close()
    print("Saved:", out)


def main():
    rows = read_rows(CSV_PATH)

    grouped_bar(
        rows,
        "Baseline Duration (s)",
        "Supervisor Duration (s)",
        "Duration (s)",
        "Scenario 3: Baseline DWA vs Safety Supervisor Duration",
        "supervisor_duration_comparison.png",
    )

    grouped_bar(
        rows,
        "Baseline Odom Speed (m/s)",
        "Supervisor Odom Speed (m/s)",
        "Mean odometry speed (m/s)",
        "Scenario 3: Baseline DWA vs Safety Supervisor Speed",
        "supervisor_odom_speed_comparison.png",
    )

    grouped_bar(
        rows,
        "Baseline Mean Risk",
        "Supervisor Mean Risk",
        "Mean risk score",
        "Scenario 3: Baseline DWA vs Safety Supervisor Mean Risk",
        "supervisor_mean_risk_comparison.png",
    )

    grouped_bar(
        rows,
        "Baseline Max Risk",
        "Supervisor Max Risk",
        "Maximum risk score",
        "Scenario 3: Baseline DWA vs Safety Supervisor Max Risk",
        "supervisor_max_risk_comparison.png",
    )

    grouped_bar(
        rows,
        "Baseline Mean Roughness",
        "Supervisor Mean Roughness",
        "Mean roughness index",
        "Scenario 3: Baseline DWA vs Safety Supervisor Mean Roughness",
        "supervisor_mean_roughness_comparison.png",
    )


if __name__ == "__main__":
    main()
