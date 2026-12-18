#!/usr/bin/env python3

import os
import csv
import math
from collections import defaultdict, Counter

import rosbag


ROOT = os.path.expanduser("~/thesis_data/scenario3_official_v1")
BASELINE_SUMMARY = os.path.join(ROOT, "analysis", "scenario3_dwa_teb_summary_by_experiment.csv")

SUP_ANALYSIS_DIR = os.path.join(ROOT, "safety_supervisor", "analysis")
BAG_LIST = os.path.join(SUP_ANALYSIS_DIR, "scenario3_dwa_supervisor_official_bag_list.txt")

SUP_METRICS_CSV = os.path.join(SUP_ANALYSIS_DIR, "scenario3_dwa_supervisor_run_metrics.csv")
COMPARISON_CSV = os.path.join(SUP_ANALYSIS_DIR, "scenario3_dwa_baseline_vs_supervisor_comparison.csv")
COMPARISON_MD = os.path.join(SUP_ANALYSIS_DIR, "scenario3_dwa_baseline_vs_supervisor_comparison.md")

FINAL_GOAL = {
    "s3e01": (18.5, 0.0),
    "s3e03": (18.5, 0.0),
    "s3e06": (18.5, 0.0),
}

EXP_LABEL = {
    "s3e01": "S3E01 Normal",
    "s3e03": "S3E03 Higher",
    "s3e06": "S3E06 Diagonal",
}


def mean(values):
    return sum(values) / len(values) if values else float("nan")


def max_or_nan(values):
    return max(values) if values else float("nan")


def fmt(x, digits=4):
    try:
        if math.isnan(float(x)):
            return ""
        return f"{float(x):.{digits}f}"
    except Exception:
        return str(x)


def detect_experiment(path):
    name = os.path.basename(path).lower()
    if "_e01_" in name or "s3e01" in name:
        return "s3e01"
    if "_e03_" in name or "s3e03" in name:
        return "s3e03"
    if "_e06_" in name or "s3e06" in name:
        return "s3e06"
    raise RuntimeError("Could not detect experiment from bag name: " + name)


def analyze_bag(path):
    exp = detect_experiment(path)

    poses = []
    cmd_abs_x = []
    odom_abs_x = []
    slip = []
    speed_error = []
    roughness = []
    risk = []
    target_speed = []
    speed_factor = []
    active_risk = []
    risk_levels = []
    result_statuses = []

    with rosbag.Bag(path, "r") as bag:
        start_t = bag.get_start_time()
        end_t = bag.get_end_time()
        duration = end_t - start_t

        topics = set(bag.get_type_and_topic_info().topics.keys())

        for topic, msg, t in bag.read_messages():
            if topic == "/move_base/result":
                result_statuses.append(msg.status.status)

            elif topic == "/odometry/filtered":
                x = msg.pose.pose.position.x
                y = msg.pose.pose.position.y
                poses.append((x, y))

                try:
                    odom_abs_x.append(abs(msg.twist.twist.linear.x))
                except Exception:
                    pass

            elif topic == "/cmd_vel":
                cmd_abs_x.append(abs(msg.linear.x))

            elif topic == "/terrain_monitor/slip_ratio":
                slip.append(float(msg.data))

            elif topic == "/terrain_monitor/speed_error":
                speed_error.append(float(msg.data))

            elif topic == "/terrain_monitor/roughness_index":
                roughness.append(float(msg.data))

            elif topic == "/terrain_monitor/risk_score":
                risk.append(float(msg.data))

            elif topic == "/safety_supervisor/target_speed":
                target_speed.append(float(msg.data))

            elif topic == "/safety_supervisor/speed_factor":
                speed_factor.append(float(msg.data))

            elif topic == "/safety_supervisor/active_risk":
                active_risk.append(float(msg.data))

            elif topic == "/safety_supervisor/risk_level":
                risk_levels.append(str(msg.data))

    path_length = 0.0
    for i in range(1, len(poses)):
        dx = poses[i][0] - poses[i - 1][0]
        dy = poses[i][1] - poses[i - 1][1]
        path_length += math.hypot(dx, dy)

    final_x, final_y = poses[-1] if poses else (float("nan"), float("nan"))
    goal_x, goal_y = FINAL_GOAL[exp]
    final_goal_error = math.hypot(final_x - goal_x, final_y - goal_y)

    y_vals = [p[1] for p in poses]
    level_counts = Counter(risk_levels)

    successful_results = sum(1 for s in result_statuses if s == 3)

    return {
        "experiment": exp,
        "experiment_label": EXP_LABEL[exp],
        "bag": path,
        "duration_s": duration,
        "move_base_results": len(result_statuses),
        "successful_results": successful_results,
        "success_rate_percent": 100.0 * successful_results / len(result_statuses) if result_statuses else 0.0,
        "path_length_m": path_length,
        "final_goal_error_m": final_goal_error,
        "final_x": final_x,
        "final_y": final_y,
        "max_abs_y": max(abs(y) for y in y_vals) if y_vals else float("nan"),
        "mean_cmd_vel_abs_x": mean(cmd_abs_x),
        "max_cmd_vel_abs_x": max_or_nan(cmd_abs_x),
        "mean_odom_speed_abs_x": mean(odom_abs_x),
        "max_odom_speed_abs_x": max_or_nan(odom_abs_x),
        "mean_slip_ratio": mean(slip),
        "max_slip_ratio": max_or_nan(slip),
        "mean_speed_error": mean(speed_error),
        "max_speed_error": max_or_nan(speed_error),
        "mean_roughness_index": mean(roughness),
        "max_roughness_index": max_or_nan(roughness),
        "mean_risk_score": mean(risk),
        "max_risk_score": max_or_nan(risk),
        "mean_target_speed": mean(target_speed),
        "min_target_speed": min(target_speed) if target_speed else float("nan"),
        "max_target_speed": max_or_nan(target_speed),
        "mean_speed_factor": mean(speed_factor),
        "low_count": level_counts.get("LOW", 0),
        "medium_count": level_counts.get("MEDIUM", 0),
        "high_count": level_counts.get("HIGH", 0),
        "very_high_count": level_counts.get("VERY_HIGH", 0),
        "terrain_topics_present": all(t in topics for t in [
            "/terrain_monitor/slip_ratio",
            "/terrain_monitor/speed_error",
            "/terrain_monitor/roughness_index",
            "/terrain_monitor/risk_score",
        ]),
        "supervisor_topics_present": all(t in topics for t in [
            "/safety_supervisor/active_risk",
            "/safety_supervisor/risk_level",
            "/safety_supervisor/speed_factor",
            "/safety_supervisor/status",
            "/safety_supervisor/target_speed",
        ]),
    }


def read_baseline_rows():
    baseline = {}

    with open(BASELINE_SUMMARY, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            exp = row["experiment"].lower()
            planner = row["planner"].lower()
            if planner == "dwa" and exp in ["s3e01", "s3e03", "s3e06"]:
                baseline[exp] = row

    return baseline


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


def main():
    os.makedirs(SUP_ANALYSIS_DIR, exist_ok=True)

    with open(BAG_LIST, "r") as f:
        bag_paths = [line.strip() for line in f if line.strip()]

    print("Supervisor bags to analyze:", len(bag_paths))

    sup_rows_raw = []
    for path in bag_paths:
        print("Analyzing:", path)
        sup_rows_raw.append(analyze_bag(path))

    metric_headers = list(sup_rows_raw[0].keys())
    write_csv(SUP_METRICS_CSV, sup_rows_raw, metric_headers)

    baseline = read_baseline_rows()

    comparison = []

    for sup in sorted(sup_rows_raw, key=lambda r: r["experiment"]):
        exp = sup["experiment"]
        b = baseline[exp]

        b_duration = float(b["mean_duration_s"])
        b_path = float(b["mean_path_length_m"])
        b_goal_error = float(b["mean_final_goal_error_m"])
        b_cmd = float(b["mean_cmd_vel_abs_x"])
        b_odom = float(b["mean_odom_speed_abs_x"])
        b_risk_mean = float(b["mean_risk_score"])
        b_risk_max = float(b["max_risk_score"])
        b_rough_mean = float(b["mean_roughness_index"])
        b_rough_max = float(b["max_roughness_index"])

        s_duration = float(sup["duration_s"])
        s_path = float(sup["path_length_m"])
        s_goal_error = float(sup["final_goal_error_m"])
        s_cmd = float(sup["mean_cmd_vel_abs_x"])
        s_odom = float(sup["mean_odom_speed_abs_x"])
        s_risk_mean = float(sup["mean_risk_score"])
        s_risk_max = float(sup["max_risk_score"])
        s_rough_mean = float(sup["mean_roughness_index"])
        s_rough_max = float(sup["max_roughness_index"])

        comparison.append({
            "Experiment": EXP_LABEL[exp],
            "Baseline Duration (s)": fmt(b_duration, 2),
            "Supervisor Duration (s)": fmt(s_duration, 2),
            "Duration Change (s)": fmt(s_duration - b_duration, 2),
            "Baseline Odom Speed (m/s)": fmt(b_odom, 4),
            "Supervisor Odom Speed (m/s)": fmt(s_odom, 4),
            "Odom Speed Change (%)": fmt(100.0 * (s_odom - b_odom) / b_odom, 1),
            "Baseline Goal Error (m)": fmt(b_goal_error, 3),
            "Supervisor Goal Error (m)": fmt(s_goal_error, 3),
            "Baseline Mean Risk": fmt(b_risk_mean, 4),
            "Supervisor Mean Risk": fmt(s_risk_mean, 4),
            "Baseline Max Risk": fmt(b_risk_max, 4),
            "Supervisor Max Risk": fmt(s_risk_max, 4),
            "Baseline Mean Roughness": fmt(b_rough_mean, 4),
            "Supervisor Mean Roughness": fmt(s_rough_mean, 4),
            "Supervisor Min Target Speed": fmt(sup["min_target_speed"], 3),
            "Supervisor Mean Target Speed": fmt(sup["mean_target_speed"], 3),
            "LOW Count": str(sup["low_count"]),
            "MEDIUM Count": str(sup["medium_count"]),
            "HIGH Count": str(sup["high_count"]),
            "VERY_HIGH Count": str(sup["very_high_count"]),
        })

    comparison_headers = list(comparison[0].keys())
    write_csv(COMPARISON_CSV, comparison, comparison_headers)
    write_markdown(COMPARISON_MD, comparison, comparison_headers)

    print("\nSaved:")
    print(SUP_METRICS_CSV)
    print(COMPARISON_CSV)
    print(COMPARISON_MD)


if __name__ == "__main__":
    main()
