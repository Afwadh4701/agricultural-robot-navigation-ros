#!/usr/bin/env python3

import os
import csv
import math
import rosbag
from statistics import mean


BAG_LIST = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/teb_official_balanced_bag_list.txt"
)

OUT_METRICS = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/teb_scenario1_balanced_metrics.csv"
)

OUT_SUMMARY = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/teb_scenario1_balanced_summary_by_experiment.csv"
)


def dist2d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def infer_experiment_name(bag_path):
    return os.path.basename(os.path.dirname(bag_path))


def infer_run_name(bag_path):
    return os.path.basename(bag_path).replace(".bag", "")


def analyze_bag(bag_path):
    experiment = infer_experiment_name(bag_path)
    run_name = infer_run_name(bag_path)

    goal_times = []
    goal_positions = []

    result_times = []
    result_statuses = []
    result_texts = []

    odom_points = []

    with rosbag.Bag(bag_path) as bag:
        bag_start = bag.get_start_time()
        bag_end = bag.get_end_time()
        bag_duration = bag_end - bag_start

        for topic, msg, t in bag.read_messages(
            topics=[
                "/move_base/current_goal",
                "/move_base/result",
                "/odometry/filtered",
            ]
        ):
            ts = t.to_sec()

            if topic == "/move_base/current_goal":
                goal_times.append(ts)
                p = msg.pose.position
                goal_positions.append((p.x, p.y, p.z))

            elif topic == "/move_base/result":
                result_times.append(ts)
                result_statuses.append(msg.status.status)
                result_texts.append(msg.status.text)

            elif topic == "/odometry/filtered":
                p = msg.pose.pose.position
                odom_points.append((ts, p.x, p.y, p.z))

    total_results = len(result_statuses)
    success_count = sum(1 for s in result_statuses if s == 3)
    final_status = result_statuses[-1] if result_statuses else None
    final_text = result_texts[-1] if result_texts else ""

    if goal_times and result_times:
        nav_start = goal_times[0]
        nav_end = result_times[-1]
        nav_duration = nav_end - nav_start
    else:
        nav_start = None
        nav_end = None
        nav_duration = None

    # Use odometry only during navigation interval, when available.
    if nav_start is not None and nav_end is not None:
        odom_nav = [
            (ts, x, y, z)
            for ts, x, y, z in odom_points
            if nav_start <= ts <= nav_end
        ]
    else:
        odom_nav = odom_points

    path_length = 0.0
    for i in range(1, len(odom_nav)):
        _, x1, y1, _ = odom_nav[i - 1]
        _, x2, y2, _ = odom_nav[i]
        path_length += math.hypot(x2 - x1, y2 - y1)

    if odom_nav:
        _, final_x, final_y, final_z = odom_nav[-1]
    elif odom_points:
        _, final_x, final_y, final_z = odom_points[-1]
    else:
        final_x = final_y = final_z = None

    if goal_positions and final_x is not None:
        gx, gy, gz = goal_positions[-1]
        final_goal_error = math.hypot(final_x - gx, final_y - gy)
    else:
        gx = gy = gz = None
        final_goal_error = None

    return {
        "experiment": experiment,
        "run_name": run_name,
        "bag_path": bag_path,
        "bag_duration_s": round(bag_duration, 3),
        "nav_duration_s": round(nav_duration, 3) if nav_duration is not None else "",
        "total_results": total_results,
        "success_count": success_count,
        "final_status": final_status if final_status is not None else "",
        "final_text": final_text,
        "path_length_m": round(path_length, 4),
        "final_x": round(final_x, 4) if final_x is not None else "",
        "final_y": round(final_y, 4) if final_y is not None else "",
        "final_z": round(final_z, 4) if final_z is not None else "",
        "goal_x": round(gx, 4) if gx is not None else "",
        "goal_y": round(gy, 4) if gy is not None else "",
        "final_goal_error_m": round(final_goal_error, 4) if final_goal_error is not None else "",
    }


def main():
    os.makedirs(os.path.dirname(OUT_METRICS), exist_ok=True)

    with open(BAG_LIST, "r") as f:
        bags = [line.strip() for line in f if line.strip()]

    print("Number of bags:", len(bags))

    rows = []
    for bag_path in bags:
        print("Analyzing:", os.path.basename(bag_path))
        rows.append(analyze_bag(bag_path))

    fieldnames = [
        "experiment",
        "run_name",
        "bag_path",
        "bag_duration_s",
        "nav_duration_s",
        "total_results",
        "success_count",
        "final_status",
        "final_text",
        "path_length_m",
        "final_x",
        "final_y",
        "final_z",
        "goal_x",
        "goal_y",
        "final_goal_error_m",
    ]

    with open(OUT_METRICS, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # Summary by experiment
    experiments = {}
    for r in rows:
        experiments.setdefault(r["experiment"], []).append(r)

    summary_rows = []
    for exp, exp_rows in sorted(experiments.items()):
        num_runs = len(exp_rows)
        success_runs = sum(1 for r in exp_rows if r["final_status"] == 3)

        navs = [float(r["nav_duration_s"]) for r in exp_rows if r["nav_duration_s"] != ""]
        paths = [float(r["path_length_m"]) for r in exp_rows if r["path_length_m"] != ""]
        errors = [float(r["final_goal_error_m"]) for r in exp_rows if r["final_goal_error_m"] != ""]

        summary_rows.append({
            "experiment": exp,
            "num_runs": num_runs,
            "success_count": success_runs,
            "success_rate_percent": round(100.0 * success_runs / num_runs, 2) if num_runs else 0,
            "mean_nav_duration_s": round(mean(navs), 3) if navs else "",
            "mean_path_length_m": round(mean(paths), 4) if paths else "",
            "mean_final_goal_error_m": round(mean(errors), 4) if errors else "",
        })

    summary_fieldnames = [
        "experiment",
        "num_runs",
        "success_count",
        "success_rate_percent",
        "mean_nav_duration_s",
        "mean_path_length_m",
        "mean_final_goal_error_m",
    ]

    with open(OUT_SUMMARY, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary_fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    print("\nSaved metrics:")
    print(OUT_METRICS)
    print("\nSaved summary:")
    print(OUT_SUMMARY)

    print("\nSummary:")
    for r in summary_rows:
        print(r)


if __name__ == "__main__":
    main()
