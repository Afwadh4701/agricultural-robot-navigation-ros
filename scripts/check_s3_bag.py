#!/usr/bin/env python3

import sys
import rosbag
import math
from statistics import mean

if len(sys.argv) < 2:
    print("Usage: python3 check_s3_bag.py <bag_path>")
    sys.exit(1)

bag_path = sys.argv[1]

results = []
xs, ys = [], []
path_length = 0.0
prev = None

cmd, odom = [], []
slip, speed_error, roughness, risk = [], [], [], []
gazebo_z = []
last_goal = None

with rosbag.Bag(bag_path) as bag:
    print("Bag:", bag_path)
    print("Bag duration:", round(bag.get_end_time() - bag.get_start_time(), 2), "s")

    topics = bag.get_type_and_topic_info()[1].keys()
    print("\nRecorded terrain topics:")
    for topic in [
        "/terrain_monitor/slip_ratio",
        "/terrain_monitor/speed_error",
        "/terrain_monitor/roughness_index",
        "/terrain_monitor/risk_score",
    ]:
        print(topic, "YES" if topic in topics else "NO")

    for topic, msg, t in bag.read_messages(topics=["/move_base/result"]):
        results.append((msg.status.status, msg.status.text))

    for topic, msg, t in bag.read_messages(topics=["/move_base/current_goal"]):
        p = msg.pose.position
        last_goal = (p.x, p.y)

    for topic, msg, t in bag.read_messages(topics=["/cmd_vel"]):
        cmd.append(abs(msg.linear.x))

    for topic, msg, t in bag.read_messages(topics=["/odometry/filtered"]):
        p = msg.pose.pose.position
        xs.append(p.x)
        ys.append(p.y)
        odom.append(abs(msg.twist.twist.linear.x))

        if prev is not None:
            dx = p.x - prev[0]
            dy = p.y - prev[1]
            step = math.sqrt(dx*dx + dy*dy)
            if step < 0.5:
                path_length += step

        prev = (p.x, p.y)

    for topic, msg, t in bag.read_messages(topics=["/terrain_monitor/slip_ratio"]):
        slip.append(msg.data)

    for topic, msg, t in bag.read_messages(topics=["/terrain_monitor/speed_error"]):
        speed_error.append(msg.data)

    for topic, msg, t in bag.read_messages(topics=["/terrain_monitor/roughness_index"]):
        roughness.append(msg.data)

    for topic, msg, t in bag.read_messages(topics=["/terrain_monitor/risk_score"]):
        risk.append(msg.data)

    for topic, msg, t in bag.read_messages(topics=["/gazebo/model_states"]):
        for i, name in enumerate(msg.name):
            if "jackal" in name.lower():
                gazebo_z.append(msg.pose[i].position.z)
                break

print("\nMove_base results:", len(results))
success = 0
for i, r in enumerate(results, start=1):
    print("Result", i, "status:", r[0], "text:", r[1])
    if r[0] == 3:
        success += 1

if xs:
    print("\nTrajectory:")
    print("x range:", round(min(xs), 3), "to", round(max(xs), 3))
    print("y range:", round(min(ys), 3), "to", round(max(ys), 3))
    print("max absolute y:", round(max(abs(y) for y in ys), 3))
    print("mean y:", round(mean(ys), 3))
    print("max positive y:", round(max(ys), 3))
    print("max negative y:", round(min(ys), 3))
    print("estimated path length:", round(path_length, 3), "m")
    print("final pose: x =", round(xs[-1], 3), "y =", round(ys[-1], 3))

    if last_goal:
        gx, gy = last_goal
        final_goal_error = math.sqrt((gx - xs[-1])**2 + (gy - ys[-1])**2)
        print("last goal: x =", round(gx, 3), "y =", round(gy, 3))
        print("final goal error from last goal:", round(final_goal_error, 3), "m")
    else:
        print("last goal: not found")

    print("Soft-sand exit check:", "PASS" if xs[-1] > 17.0 else "WARNING")
    print("Irrigation boundary check:", "PASS" if max(abs(y) for y in ys) < 3.0 else "WARNING")

def show(name, values):
    if values:
        print(name, "mean =", round(mean(values), 4), "max =", round(max(values), 4))
    else:
        print(name, ": no samples")

print("\nVelocity / terrain-risk summary:")
show("cmd_vel_abs_x", cmd)
show("odom_speed_abs_x", odom)
show("slip_ratio", slip)
show("speed_error", speed_error)
show("roughness_index", roughness)
show("risk_score", risk)
show("gazebo_jackal_z", gazebo_z)
