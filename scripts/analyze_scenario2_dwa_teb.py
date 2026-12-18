#!/usr/bin/env python3

import os
import csv
import math
import rosbag
from statistics import mean, stdev

BASE = os.path.expanduser("~/thesis_data/scenario2_official_v1")
ANALYSIS_DIR = os.path.join(BASE, "analysis")
os.makedirs(ANALYSIS_DIR, exist_ok=True)

EXPERIMENT_ORDER = [
    "s2e01_normal_uneven_terrain",
    "s2e02_reduced_speed_uneven_terrain",
    "s2e03_higher_speed_uneven_terrain",
    "s2e04_shifted_left_uneven_terrain",
    "s2e05_shifted_right_uneven_terrain",
    "s2e06_diagonal_rut_crossing",
]

DISPLAY_NAMES = {
    "s2e01_normal_uneven_terrain": "S2E01 normal uneven-terrain route",
    "s2e02_reduced_speed_uneven_terrain": "S2E02 reduced-speed uneven-terrain route",
    "s2e03_higher_speed_uneven_terrain": "S2E03 higher-speed uneven-terrain route",
    "s2e04_shifted_left_uneven_terrain": "S2E04 shifted-left route",
    "s2e05_shifted_right_uneven_terrain": "S2E05 shifted-right route",
    "s2e06_diagonal_rut_crossing": "S2E06 diagonal/rut-crossing route",
}


def official_bags(planner):
    root = os.path.join(BASE, planner)
    bag_paths = []
    for dirpath, _, filenames in os.walk(root):
        for f in filenames:
            if not f.endswith(".bag"):
                continue
            full = os.path.join(dirpath, f)
            lower = full.lower()
            if "validation" in lower or "failed" in lower or "not_official" in lower:
                continue
            bag_paths.append(full)
    return sorted(bag_paths)


def get_experiment_name(path):
    for exp in EXPERIMENT_ORDER:
        if exp in path:
            return exp
    return "unknown"


def analyze_bag(path, planner):
    total_results = 0
    successful_results = 0

    first_goal_time = None
    last_result_time = None
    last_goal_xy = None

    last_odom = None
    prev_xy = None
    path_length = 0.0

    with rosbag.Bag(path) as bag:
        bag_duration = bag.get_end_time() - bag.get_start_time()

        for topic, msg, t in bag.read_messages(topics=["/move_base/current_goal"]):
            if first_goal_time is None:
                first_goal_time = t.to_sec()
            last_goal_xy = (
                msg.pose.position.x,
                msg.pose.position.y
            )

        for topic, msg, t in bag.read_messages(topics=["/move_base/result"]):
            total_results += 1
            last_result_time = t.to_sec()
            if msg.status.status == 3:
                successful_results += 1

        for topic, msg, t in bag.read_messages(topics=["/odometry/filtered"]):
            p = msg.pose.pose.position
            if prev_xy is not None:
                dx = p.x - prev_xy[0]
                dy = p.y - prev_xy[1]
                step = math.sqrt(dx * dx + dy * dy)
                if step < 0.5:
                    path_length += step
            prev_xy = (p.x, p.y)
            last_odom = msg

    if first_goal_time is not None and last_result_time is not None:
        nav_duration = last_result_time - first_goal_time
    else:
        nav_duration = bag_duration

    if last_odom is not None:
        final_x = last_odom.pose.pose.position.x
        final_y = last_odom.pose.pose.position.y
        final_z = last_odom.pose.pose.position.z
    else:
        final_x = final_y = final_z = None

    if last_goal_xy is not None and final_x is not None:
        final_goal_error = math.sqrt((last_goal_xy[0] - final_x) ** 2 + (last_goal_xy[1] - final_y) ** 2)
        goal_x, goal_y = last_goal_xy
    else:
        final_goal_error = None
        goal_x = goal_y = None

    return {
        "planner": planner.upper(),
        "experiment": get_experiment_name(path),
        "experiment_name": DISPLAY_NAMES.get(get_experiment_name(path), get_experiment_name(path)),
        "bag_file": os.path.basename(path),
        "bag_path": path,
        "bag_duration_s": round(bag_duration, 3),
        "navigation_duration_s": round(nav_duration, 3),
        "total_goals": total_results,
        "successful_goals": successful_results,
        "success": 1 if total_results > 0 and total_results == successful_results else 0,
        "success_rate_percent": round((successful_results / total_results * 100.0), 2) if total_results else 0,
        "path_length_m": round(path_length, 3),
        "final_x": round(final_x, 3) if final_x is not None else "",
        "final_y": round(final_y, 3) if final_y is not None else "",
        "final_z": round(final_z, 3) if final_z is not None else "",
        "goal_x": round(goal_x, 3) if goal_x is not None else "",
        "goal_y": round(goal_y, 3) if goal_y is not None else "",
        "final_goal_error_m": round(final_goal_error, 3) if final_goal_error is not None else "",
    }


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows, planner):
    summary = []
    for exp in EXPERIMENT_ORDER:
        exp_rows = [r for r in rows if r["experiment"] == exp]
        if not exp_rows:
            continue

        durations = [r["navigation_duration_s"] for r in exp_rows]
        path_lengths = [r["path_length_m"] for r in exp_rows]
        errors = [r["final_goal_error_m"] for r in exp_rows if r["final_goal_error_m"] != ""]

        summary.append({
            "planner": planner.upper(),
            "experiment": exp,
            "experiment_name": DISPLAY_NAMES.get(exp, exp),
            "num_runs": len(exp_rows),
            "success_count": sum(r["success"] for r in exp_rows),
            "success_rate_percent": round(sum(r["success"] for r in exp_rows) / len(exp_rows) * 100.0, 2),
            "mean_navigation_duration_s": round(mean(durations), 3),
            "std_navigation_duration_s": round(stdev(durations), 3) if len(durations) > 1 else 0.0,
            "mean_path_length_m": round(mean(path_lengths), 3),
            "std_path_length_m": round(stdev(path_lengths), 3) if len(path_lengths) > 1 else 0.0,
            "mean_final_goal_error_m": round(mean(errors), 3) if errors else "",
            "std_final_goal_error_m": round(stdev(errors), 3) if len(errors) > 1 else 0.0,
        })
    return summary


def compare_summaries(dwa_summary, teb_summary):
    comparison = []
    for exp in EXPERIMENT_ORDER:
        d = next((r for r in dwa_summary if r["experiment"] == exp), None)
        t = next((r for r in teb_summary if r["experiment"] == exp), None)
        if not d or not t:
            continue

        comparison.append({
            "experiment": exp,
            "experiment_name": DISPLAY_NAMES.get(exp, exp),
            "dwa_success_rate_percent": d["success_rate_percent"],
            "teb_success_rate_percent": t["success_rate_percent"],
            "dwa_mean_navigation_duration_s": d["mean_navigation_duration_s"],
            "teb_mean_navigation_duration_s": t["mean_navigation_duration_s"],
            "duration_difference_teb_minus_dwa_s": round(t["mean_navigation_duration_s"] - d["mean_navigation_duration_s"], 3),
            "dwa_mean_path_length_m": d["mean_path_length_m"],
            "teb_mean_path_length_m": t["mean_path_length_m"],
            "path_length_difference_teb_minus_dwa_m": round(t["mean_path_length_m"] - d["mean_path_length_m"], 3),
            "dwa_mean_final_goal_error_m": d["mean_final_goal_error_m"],
            "teb_mean_final_goal_error_m": t["mean_final_goal_error_m"],
            "goal_error_difference_teb_minus_dwa_m": round(t["mean_final_goal_error_m"] - d["mean_final_goal_error_m"], 3),
        })
    return comparison


def main():
    all_outputs = {}

    for planner in ["dwa", "teb"]:
        rows = []
        bags = official_bags(planner)
        print("\n", planner.upper(), "official bags:", len(bags))

        for bag in bags:
            print("Analyzing:", os.path.basename(bag))
            rows.append(analyze_bag(bag, planner))

        metrics_path = os.path.join(ANALYSIS_DIR, f"{planner}_scenario2_metrics.csv")
        summary_path = os.path.join(ANALYSIS_DIR, f"{planner}_scenario2_summary_by_experiment.csv")

        write_csv(metrics_path, rows)
        summary = summarize(rows, planner)
        write_csv(summary_path, summary)

        all_outputs[planner] = summary

        print("Saved:", metrics_path)
        print("Saved:", summary_path)

    comparison = compare_summaries(all_outputs["dwa"], all_outputs["teb"])
    comparison_path = os.path.join(ANALYSIS_DIR, "scenario2_dwa_vs_teb_comparison.csv")
    write_csv(comparison_path, comparison)
    print("Saved:", comparison_path)

    print("\nDONE. Scenario 2 analysis CSV files generated.")


if __name__ == "__main__":
    main()
