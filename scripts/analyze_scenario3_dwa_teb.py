#!/usr/bin/env python3

import os
import re
import csv
import math
import statistics
import rosbag


BASE = os.path.expanduser("~/thesis_data/scenario3_official_v1")
ANALYSIS = os.path.join(BASE, "analysis")

DWA_LIST = os.path.join(ANALYSIS, "scenario3_dwa_main_official_bag_list.txt")
TEB_LIST = os.path.join(ANALYSIS, "scenario3_teb_main_official_bag_list.txt")

RUN_CSV = os.path.join(ANALYSIS, "scenario3_dwa_teb_run_metrics.csv")
SUMMARY_CSV = os.path.join(ANALYSIS, "scenario3_dwa_teb_summary_by_experiment.csv")
COMPARISON_CSV = os.path.join(ANALYSIS, "scenario3_dwa_vs_teb_comparison.csv")


LAST_GOALS = {
    "s3e01": (18.5, 0.0),
    "s3e02": (18.5, 0.0),
    "s3e03": (18.5, 0.0),
    "s3e04": (18.5, 0.25),
    "s3e05": (18.5, -0.25),
    "s3e06": (18.5, 0.0),
}


def safe_mean(values):
    return statistics.mean(values) if values else ""


def safe_max(values):
    return max(values) if values else ""


def detect_planner(path):
    if "/dwa/" in path:
        return "dwa"
    if "/teb/" in path:
        return "teb"
    return "unknown"


def detect_experiment(path):
    m = re.search(r"(s3e\d+)", path.lower())
    return m.group(1) if m else "unknown"


def detect_run(path):
    m = re.search(r"(run\d+)", os.path.basename(path).lower())
    return m.group(1) if m else "run01"


def path_length(xs, ys):
    total = 0.0
    for i in range(1, len(xs)):
        dx = xs[i] - xs[i - 1]
        dy = ys[i] - ys[i - 1]
        d = math.sqrt(dx * dx + dy * dy)
        if d < 1.0:
            total += d
    return total


def analyze_bag(path):
    planner = detect_planner(path)
    exp = detect_experiment(path)
    run = detect_run(path)

    xs, ys, zs = [], [], []
    cmd_abs_x = []
    odom_abs_x = []
    slip, speed_error, roughness, risk = [], [], [], []
    results = []

    with rosbag.Bag(path) as bag:
        duration = bag.get_end_time() - bag.get_start_time()

        topics = [
            "/move_base/result",
            "/odometry/filtered",
            "/cmd_vel",
            "/gazebo/model_states",
            "/terrain_monitor/slip_ratio",
            "/terrain_monitor/speed_error",
            "/terrain_monitor/roughness_index",
            "/terrain_monitor/risk_score",
        ]

        for topic, msg, t in bag.read_messages(topics=topics):
            if topic == "/move_base/result":
                results.append(msg.status.status)

            elif topic == "/odometry/filtered":
                p = msg.pose.pose.position
                xs.append(p.x)
                ys.append(p.y)
                try:
                    odom_abs_x.append(abs(msg.twist.twist.linear.x))
                except Exception:
                    pass

            elif topic == "/cmd_vel":
                cmd_abs_x.append(abs(msg.linear.x))

            elif topic == "/gazebo/model_states":
                try:
                    if "jackal" in msg.name:
                        idx = msg.name.index("jackal")
                        zs.append(msg.pose[idx].position.z)
                except Exception:
                    pass

            elif topic == "/terrain_monitor/slip_ratio":
                slip.append(msg.data)

            elif topic == "/terrain_monitor/speed_error":
                speed_error.append(msg.data)

            elif topic == "/terrain_monitor/roughness_index":
                roughness.append(msg.data)

            elif topic == "/terrain_monitor/risk_score":
                risk.append(msg.data)

    success_count = sum(1 for r in results if r == 3)
    result_count = len(results)

    if xs:
        final_x = xs[-1]
        final_y = ys[-1]
        min_x = min(xs)
        max_x = max(xs)
        min_y = min(ys)
        max_y = max(ys)
        mean_y = statistics.mean(ys)
        max_abs_y = max(abs(v) for v in ys)
        length = path_length(xs, ys)

        goal_x, goal_y = LAST_GOALS.get(exp, (18.5, 0.0))
        final_goal_error = math.sqrt((final_x - goal_x) ** 2 + (final_y - goal_y) ** 2)

        soft_sand_exit = "PASS" if max_x > 17.0 else "WARNING"
        irrigation_boundary = "PASS" if max_abs_y < 3.5 else "WARNING"
    else:
        final_x = final_y = min_x = max_x = min_y = max_y = mean_y = max_abs_y = ""
        length = final_goal_error = ""
        soft_sand_exit = "NO_ODOM"
        irrigation_boundary = "NO_ODOM"

    return {
        "planner": planner,
        "experiment": exp,
        "run": run,
        "bag": path,
        "bag_duration_s": round(duration, 3),
        "move_base_results": result_count,
        "success_count": success_count,
        "success_rate_percent": round(100.0 * success_count / result_count, 2) if result_count else 0.0,
        "final_x": round(final_x, 3) if final_x != "" else "",
        "final_y": round(final_y, 3) if final_y != "" else "",
        "min_x": round(min_x, 3) if min_x != "" else "",
        "max_x": round(max_x, 3) if max_x != "" else "",
        "min_y": round(min_y, 3) if min_y != "" else "",
        "max_y": round(max_y, 3) if max_y != "" else "",
        "mean_y": round(mean_y, 3) if mean_y != "" else "",
        "max_abs_y": round(max_abs_y, 3) if max_abs_y != "" else "",
        "path_length_m": round(length, 3) if length != "" else "",
        "final_goal_error_m": round(final_goal_error, 3) if final_goal_error != "" else "",
        "soft_sand_exit_check": soft_sand_exit,
        "irrigation_boundary_check": irrigation_boundary,
        "cmd_vel_abs_x_mean": round(safe_mean(cmd_abs_x), 4) if cmd_abs_x else "",
        "cmd_vel_abs_x_max": round(safe_max(cmd_abs_x), 4) if cmd_abs_x else "",
        "odom_speed_abs_x_mean": round(safe_mean(odom_abs_x), 4) if odom_abs_x else "",
        "odom_speed_abs_x_max": round(safe_max(odom_abs_x), 4) if odom_abs_x else "",
        "slip_ratio_mean": round(safe_mean(slip), 4) if slip else "",
        "slip_ratio_max": round(safe_max(slip), 4) if slip else "",
        "speed_error_mean": round(safe_mean(speed_error), 4) if speed_error else "",
        "speed_error_max": round(safe_max(speed_error), 4) if speed_error else "",
        "roughness_index_mean": round(safe_mean(roughness), 4) if roughness else "",
        "roughness_index_max": round(safe_max(roughness), 4) if roughness else "",
        "risk_score_mean": round(safe_mean(risk), 4) if risk else "",
        "risk_score_max": round(safe_max(risk), 4) if risk else "",
        "gazebo_jackal_z_mean": round(safe_mean(zs), 4) if zs else "",
        "gazebo_jackal_z_max": round(safe_max(zs), 4) if zs else "",
    }


def read_list(path):
    with open(path, "r") as f:
        return [line.strip() for line in f if line.strip()]


def write_csv(path, rows):
    if not rows:
        return

    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def make_summary(rows):
    groups = {}

    for row in rows:
        key = (row["planner"], row["experiment"])
        groups.setdefault(key, []).append(row)

    summary = []

    for (planner, exp), items in sorted(groups.items()):
        def nums(field):
            vals = []
            for item in items:
                v = item[field]
                if v != "":
                    vals.append(float(v))
            return vals

        total_results = sum(int(i["move_base_results"]) for i in items)
        total_success = sum(int(i["success_count"]) for i in items)

        summary.append({
            "planner": planner,
            "experiment": exp,
            "num_runs": len(items),
            "total_move_base_results": total_results,
            "total_success_count": total_success,
            "success_rate_percent": round(100.0 * total_success / total_results, 2) if total_results else 0.0,
            "mean_duration_s": round(statistics.mean(nums("bag_duration_s")), 3),
            "mean_path_length_m": round(statistics.mean(nums("path_length_m")), 3),
            "mean_final_goal_error_m": round(statistics.mean(nums("final_goal_error_m")), 3),
            "mean_cmd_vel_abs_x": round(statistics.mean(nums("cmd_vel_abs_x_mean")), 4),
            "mean_odom_speed_abs_x": round(statistics.mean(nums("odom_speed_abs_x_mean")), 4),
            "mean_roughness_index": round(statistics.mean(nums("roughness_index_mean")), 4),
            "max_roughness_index": round(max(nums("roughness_index_max")), 4),
            "mean_risk_score": round(statistics.mean(nums("risk_score_mean")), 4),
            "max_risk_score": round(max(nums("risk_score_max")), 4),
        })

    return summary


def make_comparison(summary):
    by_exp = {}

    for row in summary:
        by_exp.setdefault(row["experiment"], {})[row["planner"]] = row

    comparison = []

    for exp in sorted(by_exp.keys()):
        if "dwa" not in by_exp[exp] or "teb" not in by_exp[exp]:
            continue

        d = by_exp[exp]["dwa"]
        t = by_exp[exp]["teb"]

        comparison.append({
            "experiment": exp,
            "dwa_success_rate_percent": d["success_rate_percent"],
            "teb_success_rate_percent": t["success_rate_percent"],
            "dwa_mean_duration_s": d["mean_duration_s"],
            "teb_mean_duration_s": t["mean_duration_s"],
            "duration_difference_teb_minus_dwa_s": round(t["mean_duration_s"] - d["mean_duration_s"], 3),
            "dwa_mean_path_length_m": d["mean_path_length_m"],
            "teb_mean_path_length_m": t["mean_path_length_m"],
            "path_difference_teb_minus_dwa_m": round(t["mean_path_length_m"] - d["mean_path_length_m"], 3),
            "dwa_mean_goal_error_m": d["mean_final_goal_error_m"],
            "teb_mean_goal_error_m": t["mean_final_goal_error_m"],
            "goal_error_difference_teb_minus_dwa_m": round(t["mean_final_goal_error_m"] - d["mean_final_goal_error_m"], 3),
            "dwa_max_risk_score": d["max_risk_score"],
            "teb_max_risk_score": t["max_risk_score"],
            "dwa_max_roughness_index": d["max_roughness_index"],
            "teb_max_roughness_index": t["max_roughness_index"],
        })

    return comparison


def main():
    os.makedirs(ANALYSIS, exist_ok=True)

    bags = read_list(DWA_LIST) + read_list(TEB_LIST)

    print("Total bags to analyze:", len(bags))

    rows = []
    for i, bag in enumerate(bags, start=1):
        print("[%02d/%02d] %s" % (i, len(bags), bag))
        rows.append(analyze_bag(bag))

    write_csv(RUN_CSV, rows)

    summary = make_summary(rows)
    write_csv(SUMMARY_CSV, summary)

    comparison = make_comparison(summary)
    write_csv(COMPARISON_CSV, comparison)

    print("\nSaved:")
    print(RUN_CSV)
    print(SUMMARY_CSV)
    print(COMPARISON_CSV)

    print("\nQuick summary:")
    for row in summary:
        print(row)

    print("\nDWA vs TEB comparison:")
    for row in comparison:
        print(row)


if __name__ == "__main__":
    main()
