#!/usr/bin/env python3

import os
import csv
import matplotlib.pyplot as plt

ANALYSIS_DIR = os.path.expanduser("~/thesis_data/scenario3_official_v1/analysis")
FIG_DIR = os.path.join(ANALYSIS_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

COMPARISON_CSV = os.path.join(ANALYSIS_DIR, "scenario3_dwa_vs_teb_comparison.csv")

LABELS = {
    "s3e01": "S3E01\nNormal",
    "s3e02": "S3E02\nReduced",
    "s3e03": "S3E03\nHigher",
    "s3e04": "S3E04\nLeft",
    "s3e05": "S3E05\nRight",
    "s3e06": "S3E06\nDiagonal",
}


def read_rows(path):
    with open(path, "r") as f:
        return list(csv.DictReader(f))


def grouped_bar(rows, dwa_field, teb_field, ylabel, title, output_name):
    experiments = [r["experiment"] for r in rows]
    labels = [LABELS.get(e, e) for e in experiments]

    dwa_vals = [float(r[dwa_field]) for r in rows]
    teb_vals = [float(r[teb_field]) for r in rows]

    x = list(range(len(rows)))
    width = 0.35

    plt.figure(figsize=(10, 5))
    plt.bar([i - width / 2 for i in x], dwa_vals, width, label="DWA")
    plt.bar([i + width / 2 for i in x], teb_vals, width, label="TEB")

    plt.xticks(x, labels)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.tight_layout()

    out_path = os.path.join(FIG_DIR, output_name)
    plt.savefig(out_path, dpi=300)
    plt.close()

    print("Saved:", out_path)


def main():
    rows = read_rows(COMPARISON_CSV)

    grouped_bar(
        rows,
        "dwa_mean_duration_s",
        "teb_mean_duration_s",
        "Mean duration (s)",
        "Scenario 3: DWA vs TEB Mean Navigation Duration",
        "scenario3_duration_dwa_vs_teb.png",
    )

    grouped_bar(
        rows,
        "dwa_mean_path_length_m",
        "teb_mean_path_length_m",
        "Mean path length (m)",
        "Scenario 3: DWA vs TEB Mean Path Length",
        "scenario3_path_length_dwa_vs_teb.png",
    )

    grouped_bar(
        rows,
        "dwa_mean_goal_error_m",
        "teb_mean_goal_error_m",
        "Mean final goal error (m)",
        "Scenario 3: DWA vs TEB Final Goal Error",
        "scenario3_goal_error_dwa_vs_teb.png",
    )

    grouped_bar(
        rows,
        "dwa_max_risk_score",
        "teb_max_risk_score",
        "Maximum risk score",
        "Scenario 3: DWA vs TEB Maximum Risk Score",
        "scenario3_max_risk_score_dwa_vs_teb.png",
    )

    grouped_bar(
        rows,
        "dwa_max_roughness_index",
        "teb_max_roughness_index",
        "Maximum roughness index",
        "Scenario 3: DWA vs TEB Maximum Roughness Index",
        "scenario3_max_roughness_dwa_vs_teb.png",
    )


if __name__ == "__main__":
    main()
