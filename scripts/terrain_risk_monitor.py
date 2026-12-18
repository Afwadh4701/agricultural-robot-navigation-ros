#!/usr/bin/env python3

import rospy
import math
from collections import deque

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Float32


class TerrainRiskMonitor:
    def __init__(self):
        rospy.init_node("terrain_risk_monitor")

        self.cmd_x = 0.0
        self.cmd_theta = 0.0

        self.last_time = None
        self.last_vx = None
        self.acc_window = deque(maxlen=30)
        self.yaw_rate_window = deque(maxlen=30)

        self.min_cmd_for_slip = rospy.get_param("~min_cmd_for_slip", 0.05)

        self.slip_pub = rospy.Publisher("/terrain_monitor/slip_ratio", Float32, queue_size=10)
        self.speed_error_pub = rospy.Publisher("/terrain_monitor/speed_error", Float32, queue_size=10)
        self.roughness_pub = rospy.Publisher("/terrain_monitor/roughness_index", Float32, queue_size=10)
        self.risk_pub = rospy.Publisher("/terrain_monitor/risk_score", Float32, queue_size=10)

        rospy.Subscriber("/cmd_vel", Twist, self.cmd_callback)
        rospy.Subscriber("/odometry/filtered", Odometry, self.odom_callback)

        rospy.loginfo("Terrain risk monitor started.")
        rospy.loginfo("Publishing slip_ratio, speed_error, roughness_index, and risk_score.")

    def cmd_callback(self, msg):
        self.cmd_x = msg.linear.x
        self.cmd_theta = msg.angular.z

    def odom_callback(self, msg):
        now = msg.header.stamp.to_sec()
        if now <= 0:
            now = rospy.Time.now().to_sec()

        odom_vx = msg.twist.twist.linear.x
        odom_wz = msg.twist.twist.angular.z

        cmd_abs = abs(self.cmd_x)
        odom_abs = abs(odom_vx)

        # Slip proxy / velocity mismatch.
        # If the robot is commanded to move but achieved velocity is lower,
        # the ratio increases toward 1.
        if cmd_abs > self.min_cmd_for_slip:
            speed_error = abs(cmd_abs - odom_abs)
            slip_ratio = max(0.0, (cmd_abs - odom_abs) / max(cmd_abs, 1e-6))
        else:
            speed_error = 0.0
            slip_ratio = 0.0

        # Roughness proxy from acceleration variation and yaw-rate variation.
        if self.last_time is not None and self.last_vx is not None:
            dt = now - self.last_time
            if dt > 1e-4:
                ax = (odom_vx - self.last_vx) / dt
                self.acc_window.append(ax)
                self.yaw_rate_window.append(odom_wz)

        self.last_time = now
        self.last_vx = odom_vx

        roughness_index = self.compute_roughness()

        # Simple normalized risk score.
        # Slip is weighted strongly because this thesis focuses on soft/rough terrain.
        risk_score = 0.65 * min(slip_ratio, 1.0) + 0.35 * min(roughness_index, 1.0)
        risk_score = max(0.0, min(risk_score, 1.0))

        self.slip_pub.publish(Float32(slip_ratio))
        self.speed_error_pub.publish(Float32(speed_error))
        self.roughness_pub.publish(Float32(roughness_index))
        self.risk_pub.publish(Float32(risk_score))

    def compute_roughness(self):
        if len(self.acc_window) < 5:
            return 0.0

        acc_mean = sum(self.acc_window) / len(self.acc_window)
        acc_var = sum((a - acc_mean) ** 2 for a in self.acc_window) / len(self.acc_window)
        acc_std = math.sqrt(acc_var)

        if len(self.yaw_rate_window) >= 5:
            yaw_mean = sum(self.yaw_rate_window) / len(self.yaw_rate_window)
            yaw_var = sum((w - yaw_mean) ** 2 for w in self.yaw_rate_window) / len(self.yaw_rate_window)
            yaw_std = math.sqrt(yaw_var)
        else:
            yaw_std = 0.0

        # Normalize into a 0–1 roughness-like proxy.
        # These constants can be discussed as empirical scaling values.
        roughness = 0.6 * min(acc_std / 0.8, 1.0) + 0.4 * min(yaw_std / 0.8, 1.0)
        return max(0.0, min(roughness, 1.0))

    def spin(self):
        rospy.spin()


if __name__ == "__main__":
    monitor = TerrainRiskMonitor()
    monitor.spin()
