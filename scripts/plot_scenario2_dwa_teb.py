#!/usr/bin/env python3

import csv
import os
import matplotlib.pyplot as plt

ANALYSIS_DIR = os.path.expanduser("~/thesis_data/scenario2_official_v1/analysis")
CSV_PATH = os.path.join(ANALYSIS_DIR, "scenario2_dwa_vs_teb_comparison.csv")

rows = []
with open(CSV_PATH, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

labels = ["S2E01", "S2E02", "S2E03", "S2E04", "S2E05", "S2E06"]
x = range(len(labels))

dwa_duration = [float(r["dwa_mean_navigation_duration_s"]) for r in rows]
teb_duration = [float(r["teb_mean_navigation_duration_s"]) for r in rows]

dwa_path = [float(r["dwa_mean_path_length_m"]) for r in rows]
teb_path = [float(r["teb_mean_path_length_m"]) for r in rows]

dwa_error = [float(r["dwa_mean_final_goal_error_m"]) for r in rows]
teb_error = [float(r["teb_mean_final_goal_error_m"]) for r in rows]

duration_diff = [float(r["duration_difference_teb_minus_dwa_s"]) for r in rows]

# 1. Navigation duration comparison
plt.figure(figsize=(10, 6))
plt.plot(labels, dwa_duration, marker="o", label="DWA")
plt.plot(labels, teb_duration, marker="o", label="TEB")
plt.xlabel("Scenario 2 experiment")
plt.ylabel("Mean navigation duration (s)")
plt.title("Scenario 2: DWA vs TEB mean navigation duration")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(ANALYSIS_DIR, "scenario2_dwa_vs_teb_navigation_duration.png"), dpi=300)
plt.close()

# 2. Path length comparison
plt.figure(figsize=(10, 6))
plt.plot(labels, dwa_path, marker="o", label="DWA")
plt.plot(labels, teb_path, marker="o", label="TEB")
plt.xlabel("Scenario 2 experiment")
plt.ylabel("Mean path length (m)")
plt.title("Scenario 2: DWA vs TEB mean path length")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(ANALYSIS_DIR, "scenario2_dwa_vs_teb_path_length.png"), dpi=300)
plt.close()

# 3. Final goal error comparison
plt.figure(figsize=(10, 6))
plt.plot(labels, dwa_error, marker="o", label="DWA")
plt.plot(labels, teb_error, marker="o", label="TEB")
plt.xlabel("Scenario 2 experiment")
plt.ylabel("Mean final goal error (m)")
plt.title("Scenario 2: DWA vs TEB mean final goal error")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(ANALYSIS_DIR, "scenario2_dwa_vs_teb_final_goal_error.png"), dpi=300)
plt.close()

# 4. TEB minus DWA duration difference
plt.figure(figsize=(10, 6))
plt.bar(labels, duration_diff)
plt.xlabel("Scenario 2 experiment")
plt.ylabel("TEB duration - DWA duration (s)")
plt.title("Scenario 2: additional time taken by TEB compared with DWA")
plt.grid(True, axis="y")
plt.tight_layout()
plt.savefig(os.path.join(ANALYSIS_DIR, "scenario2_teb_minus_dwa_duration_difference.png"), dpi=300)
plt.close()

print("Scenario 2 plots saved in:", ANALYSIS_DIR)
