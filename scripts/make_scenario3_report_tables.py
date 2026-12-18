#!/usr/bin/env python3

import os
import csv

ANALYSIS_DIR = os.path.expanduser("~/thesis_data/scenario3_official_v1/analysis")
REPORT_DIR = os.path.expanduser("~/thesis_data/scenario3_official_v1/report_ready/tables")
os.makedirs(REPORT_DIR, exist_ok=True)

SUMMARY_CSV = os.path.join(ANALYSIS_DIR, "scenario3_dwa_teb_summary_by_experiment.csv")
COMPARISON_CSV = os.path.join(ANALYSIS_DIR, "scenario3_dwa_vs_teb_comparison.csv")

SUMMARY_OUT_CSV = os.path.join(REPORT_DIR, "scenario3_final_summary_table.csv")
SUMMARY_OUT_MD = os.path.join(REPORT_DIR, "scenario3_final_summary_table.md")
SUMMARY_OUT_TEX = os.path.join(REPORT_DIR, "scenario3_final_summary_table.tex")

COMPARISON_OUT_CSV = os.path.join(REPORT_DIR, "scenario3_dwa_vs_teb_comparison_table.csv")
COMPARISON_OUT_MD = os.path.join(REPORT_DIR, "scenario3_dwa_vs_teb_comparison_table.md")
COMPARISON_OUT_TEX = os.path.join(REPORT_DIR, "scenario3_dwa_vs_teb_comparison_table.tex")

EXP_NAMES = {
    "s3e01": "S3E01 Normal",
    "s3e02": "S3E02 Reduced",
    "s3e03": "S3E03 Higher",
    "s3e04": "S3E04 Shifted Left",
    "s3e05": "S3E05 Shifted Right",
    "s3e06": "S3E06 Diagonal",
}


def read_csv(path):
    with open(path, "r") as f:
        return list(csv.DictReader(f))


def fmt(value, digits=3):
    try:
        return f"{float(value):.{digits}f}"
    except Exception:
        return str(value)


def write_csv(path, rows, headers):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(path, rows, headers):
    with open(path, "w") as f:
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("| " + " | ".join(["---"] * len(headers)) + " |\n")
        for row in rows:
            f.write("| " + " | ".join(str(row[h]) for h in headers) + " |\n")


def write_latex(path, rows, headers, caption, label):
    with open(path, "w") as f:
        f.write("\\begin{table}[ht]\n")
        f.write("\\centering\n")
        f.write("\\caption{" + caption + "}\n")
        f.write("\\label{" + label + "}\n")
        f.write("\\resizebox{\\textwidth}{!}{%\n")
        f.write("\\begin{tabular}{" + "l" * len(headers) + "}\n")
        f.write("\\hline\n")
        f.write(" & ".join(headers) + " \\\\\n")
        f.write("\\hline\n")
        for row in rows:
            f.write(" & ".join(str(row[h]) for h in headers) + " \\\\\n")
        f.write("\\hline\n")
        f.write("\\end{tabular}%\n")
        f.write("}\n")
        f.write("\\end{table}\n")


def make_summary_table():
    rows = read_csv(SUMMARY_CSV)

    clean = []
    for r in rows:
        clean.append({
            "Experiment": EXP_NAMES.get(r["experiment"], r["experiment"]),
            "Planner": r["planner"].upper(),
            "Runs": r["num_runs"],
            "Success (%)": fmt(r["success_rate_percent"], 1),
            "Mean Duration (s)": fmt(r["mean_duration_s"], 2),
            "Mean Path (m)": fmt(r["mean_path_length_m"], 3),
            "Mean Goal Error (m)": fmt(r["mean_final_goal_error_m"], 3),
            "Mean Risk": fmt(r["mean_risk_score"], 4),
            "Max Risk": fmt(r["max_risk_score"], 4),
            "Max Roughness": fmt(r["max_roughness_index"], 4),
        })

    headers = [
        "Experiment",
        "Planner",
        "Runs",
        "Success (%)",
        "Mean Duration (s)",
        "Mean Path (m)",
        "Mean Goal Error (m)",
        "Mean Risk",
        "Max Risk",
        "Max Roughness",
    ]

    write_csv(SUMMARY_OUT_CSV, clean, headers)
    write_markdown(SUMMARY_OUT_MD, clean, headers)
    write_latex(
        SUMMARY_OUT_TEX,
        clean,
        headers,
        "Scenario 3 DWA and TEB summary results.",
        "tab:scenario3_summary",
    )


def make_comparison_table():
    rows = read_csv(COMPARISON_CSV)

    clean = []
    for r in rows:
        clean.append({
            "Experiment": EXP_NAMES.get(r["experiment"], r["experiment"]),
            "DWA Duration (s)": fmt(r["dwa_mean_duration_s"], 2),
            "TEB Duration (s)": fmt(r["teb_mean_duration_s"], 2),
            "TEB-DWA Duration (s)": fmt(r["duration_difference_teb_minus_dwa_s"], 2),
            "DWA Goal Error (m)": fmt(r["dwa_mean_goal_error_m"], 3),
            "TEB Goal Error (m)": fmt(r["teb_mean_goal_error_m"], 3),
            "TEB-DWA Goal Error (m)": fmt(r["goal_error_difference_teb_minus_dwa_m"], 3),
            "DWA Max Risk": fmt(r["dwa_max_risk_score"], 4),
            "TEB Max Risk": fmt(r["teb_max_risk_score"], 4),
        })

    headers = [
        "Experiment",
        "DWA Duration (s)",
        "TEB Duration (s)",
        "TEB-DWA Duration (s)",
        "DWA Goal Error (m)",
        "TEB Goal Error (m)",
        "TEB-DWA Goal Error (m)",
        "DWA Max Risk",
        "TEB Max Risk",
    ]

    write_csv(COMPARISON_OUT_CSV, clean, headers)
    write_markdown(COMPARISON_OUT_MD, clean, headers)
    write_latex(
        COMPARISON_OUT_TEX,
        clean,
        headers,
        "Scenario 3 DWA versus TEB comparison.",
        "tab:scenario3_dwa_teb_comparison",
    )


def main():
    make_summary_table()
    make_comparison_table()

    print("Saved report-ready tables:")
    print(SUMMARY_OUT_CSV)
    print(SUMMARY_OUT_MD)
    print(SUMMARY_OUT_TEX)
    print(COMPARISON_OUT_CSV)
    print(COMPARISON_OUT_MD)
    print(COMPARISON_OUT_TEX)


if __name__ == "__main__":
    main()
