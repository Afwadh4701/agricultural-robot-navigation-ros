#!/usr/bin/env python3

import os
import csv

DWA_SUMMARY = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/dwa_scenario1_summary_by_experiment.csv"
)

TEB_SUMMARY = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/teb_scenario1_balanced_summary_by_experiment.csv"
)

OUT_COMPARE = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/dwa_vs_teb_scenario1_comparison.csv"
)


def read_summary(path):
    data = {}
    with open(path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            exp = row["experiment"]
            data[exp] = row
    return data


def to_float(value):
    try:
        return float(value)
    except Exception:
        return None


def main():
    dwa = read_summary(DWA_SUMMARY)
    teb = read_summary(TEB_SUMMARY)

    experiments = sorted(set(dwa.keys()) & set(teb.keys()))

    rows = []

    for exp in experiments:
        d = dwa[exp]
        t = teb[exp]

        d_dur = to_float(d.get("mean_nav_duration_s", ""))
        t_dur = to_float(t.get("mean_nav_duration_s", ""))

        d_path = to_float(d.get("mean_path_length_m", ""))
        t_path = to_float(t.get("mean_path_length_m", ""))

        d_err = to_float(d.get("mean_final_goal_error_m", ""))
        t_err = to_float(t.get("mean_final_goal_error_m", ""))

        d_success = to_float(d.get("success_rate_percent", ""))
        t_success = to_float(t.get("success_rate_percent", ""))

        duration_delta = t_dur - d_dur if d_dur is not None and t_dur is not None else None
        path_delta = t_path - d_path if d_path is not None and t_path is not None else None
        error_delta = t_err - d_err if d_err is not None and t_err is not None else None

        duration_ratio = t_dur / d_dur if d_dur not in (None, 0) and t_dur is not None else None
        path_ratio = t_path / d_path if d_path not in (None, 0) and t_path is not None else None

        rows.append({
            "experiment": exp,

            "dwa_num_runs": d.get("num_runs", ""),
            "teb_num_runs": t.get("num_runs", ""),

            "dwa_success_rate_percent": d_success,
            "teb_success_rate_percent": t_success,

            "dwa_mean_nav_duration_s": d_dur,
            "teb_mean_nav_duration_s": t_dur,
            "teb_minus_dwa_duration_s": round(duration_delta, 3) if duration_delta is not None else "",
            "teb_over_dwa_duration_ratio": round(duration_ratio, 3) if duration_ratio is not None else "",

            "dwa_mean_path_length_m": d_path,
            "teb_mean_path_length_m": t_path,
            "teb_minus_dwa_path_length_m": round(path_delta, 4) if path_delta is not None else "",
            "teb_over_dwa_path_ratio": round(path_ratio, 3) if path_ratio is not None else "",

            "dwa_mean_final_goal_error_m": d_err,
            "teb_mean_final_goal_error_m": t_err,
            "teb_minus_dwa_goal_error_m": round(error_delta, 4) if error_delta is not None else "",
        })

    fieldnames = [
        "experiment",
        "dwa_num_runs",
        "teb_num_runs",
        "dwa_success_rate_percent",
        "teb_success_rate_percent",
        "dwa_mean_nav_duration_s",
        "teb_mean_nav_duration_s",
        "teb_minus_dwa_duration_s",
        "teb_over_dwa_duration_ratio",
        "dwa_mean_path_length_m",
        "teb_mean_path_length_m",
        "teb_minus_dwa_path_length_m",
        "teb_over_dwa_path_ratio",
        "dwa_mean_final_goal_error_m",
        "teb_mean_final_goal_error_m",
        "teb_minus_dwa_goal_error_m",
    ]

    with open(OUT_COMPARE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("Saved comparison:")
    print(OUT_COMPARE)

    print("\nDWA vs TEB Scenario 1 comparison:")
    for r in rows:
        print(
            r["experiment"],
            "| DWA dur:", r["dwa_mean_nav_duration_s"],
            "| TEB dur:", r["teb_mean_nav_duration_s"],
            "| Δ:", r["teb_minus_dwa_duration_s"],
            "| DWA path:", r["dwa_mean_path_length_m"],
            "| TEB path:", r["teb_mean_path_length_m"],
        )


if __name__ == "__main__":
    main()
