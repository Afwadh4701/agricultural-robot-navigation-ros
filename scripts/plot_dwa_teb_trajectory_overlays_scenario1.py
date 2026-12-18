#!/usr/bin/env python3

import os
import math
import rosbag
import matplotlib.pyplot as plt


OUT_DIR = os.path.expanduser(
    "~/thesis_data/scenario1_official_v3/analysis/plots_dwa_vs_teb/trajectory_overlays"
)

os.makedirs(OUT_DIR, exist_ok=True)


CASES = [
    {
        "name": "s1e01_normal_speed",
        "title": "Scenario 1 S1E01: normal route trajectory",
        "dwa": os.path.expanduser("~/thesis_data/scenario1_official_v3/dwa/s1e01_normal_speed/s1_v3_e01_dwa_run01_dense_16m.bag"),
        "teb": os.path.expanduser("~/thesis_data/scenario1_official_v3/teb/s1e01_normal_speed/s1_v3_e01_teb_run01_normal_0p30_balanced_fix_dense_16m.bag"),
        "obstacle": None,
    },
    {
        "name": "s1e10_single_goal_16m",
        "title": "Scenario 1 S1E10: single-goal 16 m trajectory",
        "dwa": os.path.expanduser("~/thesis_data/scenario1_official_v3/dwa/s1e10_single_goal_16m/s1_v3_e10_dwa_run01_single_goal_0p35_16m.bag"),
        "teb": os.path.expanduser("~/thesis_data/scenario1_official_v3/teb/s1e10_single_goal_16m/s1_v3_e10_teb_run01_single_goal_0p30_balanced_fix_16m.bag"),
        "obstacle": None,
    },
    {
        "name": "s1e11_full_soft_sand_crossing",
        "title": "Scenario 1 S1E11: full soft-sand crossing trajectory",
        "dwa": os.path.expanduser("~/thesis_data/scenario1_official_v3/dwa/s1e11_full_soft_sand_crossing/s1_v3_e11_dwa_run01_full_soft_sand_crossing_0p35.bag"),
        "teb": os.path.expanduser("~/thesis_data/scenario1_official_v3/teb/s1e11_full_soft_sand_crossing/s1_v3_e11_teb_run01_full_soft_sand_crossing_match_dwa_0p30_balanced_fix.bag"),
        "obstacle": None,
    },
    {
        "name": "s1e12_obstacle_avoidance",
        "title": "Scenario 1 S1E12: obstacle avoidance trajectory",
        "dwa": os.path.expanduser("~/thesis_data/scenario1_official_v3/dwa/s1e12_obstacle_avoidance_rviz_demo/s1_v3_e12_dwa_run01_obstacle_avoidance_0p35.bag"),
        "teb": os.path.expanduser("~/thesis_data/scenario1_official_v3/teb/s1e12_obstacle_avoidance_rviz_demo/s1_v3_e12_teb_run01_obstacle_avoidance_temp_obstacle_0p30_balanced_fix.bag"),
        "obstacle": (8.0, 0.0),
    },
]


def extract_trajectory(bag_path):
    goal_times = []
    result_times = []
    points = []

    if not os.path.exists(bag_path):
        print("Missing bag:", bag_path)
        return [], [], []

    with rosbag.Bag(bag_path) as bag:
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

            elif topic == "/move_base/result":
                result_times.append(ts)

            elif topic == "/odometry/filtered":
                p = msg.pose.pose.position
                points.append((ts, p.x, p.y))

    if goal_times and result_times:
        start = goal_times[0]
        end = result_times[-1]
        points = [(ts, x, y) for ts, x, y in points if start <= ts <= end]

    xs = [p[1] for p in points]
    ys = [p[2] for p in points]

    return xs, ys, points


def plot_case(case):
    dwa_x, dwa_y, dwa_points = extract_trajectory(case["dwa"])
    teb_x, teb_y, teb_points = extract_trajectory(case["teb"])

    if not dwa_points or not teb_points:
        print("Skipping due to missing data:", case["name"])
        return

    plt.figure(figsize=(10, 7))

    plt.plot(dwa_x, dwa_y, linewidth=2, label="DWA")
    plt.plot(teb_x, teb_y, linewidth=2, label="TEB")

    # Start and end markers
    plt.scatter(dwa_x[0], dwa_y[0], marker="o", label="Start")
    plt.scatter(dwa_x[-1], dwa_y[-1], marker="x", label="DWA final")
    plt.scatter(teb_x[-1], teb_y[-1], marker="+", label="TEB final")

    # Approximate soft-sand region boundary used for visual reference.
    # The yellow patch in Gazebo is approximately around x=2 to x=14.
    plt.axvline(2.0, linestyle="--", linewidth=1)
    plt.axvline(14.0, linestyle="--", linewidth=1)

    if case["obstacle"] is not None:
        ox, oy = case["obstacle"]
        plt.scatter([ox], [oy], marker="s", s=120, label="Temporary obstacle")

    plt.xlabel("x position (m)")
    plt.ylabel("y position (m)")
    plt.title(case["title"])
    plt.axis("equal")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    out_path = os.path.join(OUT_DIR, case["name"] + "_dwa_teb_overlay.png")
    plt.savefig(out_path, dpi=300)
    plt.close()

    print("Saved:", out_path)


def main():
    for case in CASES:
        plot_case(case)

    print("\nTrajectory overlays saved in:")
    print(OUT_DIR)


if __name__ == "__main__":
    main()
