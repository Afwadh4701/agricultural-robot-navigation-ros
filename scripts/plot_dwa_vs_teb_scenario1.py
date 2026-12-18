#!/usr/bin/env python3

import os
import csv
import matplotlib.pyplot as plt

COMPARE_CSV = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/dwa_vs_teb_scenario1_comparison.csv"
)

OUT_DIR = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/plots_dwa_vs_teb"
)

os.makedirs(OUT_DIR, exist_ok=True)


def to_float(value):
    try:
        return float(value)
    except Exception:
        return 0.0


def read_csv(path):
    rows = []
    with open(path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


rows = read_csv(COMPARE_CSV)

labels = [r["experiment"].replace("_", "\n") for r in rows]


def get_col(name):
    return [to_float(r[name]) for r in rows]


def save_bar_plot(dwa_col, teb_col, ylabel, title, filename):
    dwa_vals = get_col(dwa_col)
    teb_vals = get_col(teb_col)

    x = list(range(len(rows)))
    width = 0.38

    plt.figure(figsize=(15, 6))
    plt.bar([i - width / 2 for i in x], dwa_vals, width, label="DWA")
    plt.bar([i + width / 2 for i in x], teb_vals, width, label="TEB")

    plt.xticks(x, labels, fontsize=8)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.tight_layout()

    out_path = os.path.join(OUT_DIR, filename)
    plt.savefig(out_path, dpi=300)
    plt.close()
    print("Saved:", out_path)


def save_delta_plot(delta_col, ylabel, title, filename):
    vals = get_col(delta_col)
    x = list(range(len(rows)))

    plt.figure(figsize=(15, 6))
    plt.bar(x, vals)
    plt.axhline(0, linewidth=1)

    plt.xticks(x, labels, fontsize=8)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.tight_layout()

    out_path = os.path.join(OUT_DIR, filename)
    plt.savefig(out_path, dpi=300)
    plt.close()
    print("Saved:", out_path)


save_bar_plot(
    "dwa_mean_nav_duration_s",
    "teb_mean_nav_duration_s",
    "Mean navigation duration (s)",
    "Scenario 1: DWA vs TEB mean navigation duration",
    "dwa_vs_teb_mean_navigation_duration.png"
)

save_delta_plot(
    "teb_minus_dwa_duration_s",
    "TEB - DWA duration (s)",
    "Scenario 1: navigation duration difference",
    "teb_minus_dwa_navigation_duration.png"
)

save_bar_plot(
    "dwa_mean_path_length_m",
    "teb_mean_path_length_m",
    "Mean path length (m)",
    "Scenario 1: DWA vs TEB mean path length",
    "dwa_vs_teb_mean_path_length.png"
)

save_delta_plot(
    "teb_minus_dwa_path_length_m",
    "TEB - DWA path length (m)",
    "Scenario 1: path length difference",
    "teb_minus_dwa_path_length.png"
)

save_bar_plot(
    "dwa_mean_final_goal_error_m",
    "teb_mean_final_goal_error_m",
    "Mean final goal error (m)",
    "Scenario 1: DWA vs TEB final goal error",
    "dwa_vs_teb_final_goal_error.png"
)

save_bar_plot(
    "dwa_success_rate_percent",
    "teb_success_rate_percent",
    "Success rate (%)",
    "Scenario 1: DWA vs TEB success rate",
    "dwa_vs_teb_success_rate.png"
)

print("\nAll plots saved in:")
print(OUT_DIR)
