#!/usr/bin/env python3

import rospy
import dynamic_reconfigure.client
from std_msgs.msg import Float32, String


class SafetyVelocitySupervisor:
    def __init__(self):
        rospy.init_node("safety_velocity_supervisor")

        self.planner = rospy.get_param("~planner", "dwa")
        self.base_speed = float(rospy.get_param("~base_speed", 0.30))
        self.min_speed = float(rospy.get_param("~min_speed", 0.10))
        self.update_rate = float(rospy.get_param("~update_rate", 2.0))

        self.risk_low = float(rospy.get_param("~risk_low", 0.25))
        self.risk_medium = float(rospy.get_param("~risk_medium", 0.45))
        self.risk_high = float(rospy.get_param("~risk_high", 0.65))

        self.factor_medium = float(rospy.get_param("~factor_medium", 0.80))
        self.factor_high = float(rospy.get_param("~factor_high", 0.60))
        self.factor_very_high = float(rospy.get_param("~factor_very_high", 0.40))

        self.hold_time = float(rospy.get_param("~hold_time", 2.0))

        self.latest_risk = 0.0
        self.active_level = "LOW"
        self.active_factor = 1.0
        self.last_level = None
        self.hold_until = rospy.Time.now()

        if self.planner.lower() == "dwa":
            self.dyn_name = "/move_base/DWAPlannerROS"
        elif self.planner.lower() == "teb":
            self.dyn_name = "/move_base/TebLocalPlannerROS"
        else:
            rospy.logerr("Unknown planner: %s", self.planner)
            raise RuntimeError("Unknown planner")

        rospy.loginfo("Connecting to dynamic reconfigure server: %s", self.dyn_name)
        self.client = dynamic_reconfigure.client.Client(self.dyn_name, timeout=10.0)

        self.level_pub = rospy.Publisher("/safety_supervisor/risk_level", String, queue_size=10)
        self.speed_pub = rospy.Publisher("/safety_supervisor/target_speed", Float32, queue_size=10)
        self.factor_pub = rospy.Publisher("/safety_supervisor/speed_factor", Float32, queue_size=10)
        self.risk_pub = rospy.Publisher("/safety_supervisor/active_risk", Float32, queue_size=10)
        self.status_pub = rospy.Publisher("/safety_supervisor/status", String, queue_size=10)

        rospy.Subscriber("/terrain_monitor/risk_score", Float32, self.risk_cb)

        rospy.on_shutdown(self.restore_baseline)

        rospy.loginfo("Safety supervisor started.")
        rospy.loginfo("Planner: %s", self.planner)
        rospy.loginfo("Base speed: %.3f m/s", self.base_speed)
        rospy.loginfo("Risk thresholds: low %.2f, medium %.2f, high %.2f",
                      self.risk_low, self.risk_medium, self.risk_high)

    def risk_cb(self, msg):
        self.latest_risk = max(0.0, min(1.0, msg.data))

    def compute_level(self, risk):
        if risk >= self.risk_high:
            return "VERY_HIGH", self.factor_very_high
        elif risk >= self.risk_medium:
            return "HIGH", self.factor_high
        elif risk >= self.risk_low:
            return "MEDIUM", self.factor_medium
        else:
            return "LOW", 1.0

    def apply_speed(self, level, factor):
        target_speed = max(self.min_speed, self.base_speed * factor)

        if self.planner.lower() == "dwa":
            config = {
                "max_vel_x": target_speed,
                "max_vel_trans": target_speed,
            }

            if level == "VERY_HIGH":
                config["acc_lim_x"] = 0.40
                config["acc_lim_trans"] = 0.08
            elif level == "HIGH":
                config["acc_lim_x"] = 0.55
                config["acc_lim_trans"] = 0.10
            else:
                config["acc_lim_x"] = 0.80
                config["acc_lim_trans"] = 0.10

        else:
            config = {
                "max_vel_x": target_speed,
            }

            if level == "VERY_HIGH":
                config["acc_lim_x"] = 0.35
            elif level == "HIGH":
                config["acc_lim_x"] = 0.50
            else:
                config["acc_lim_x"] = 0.70

        try:
            self.client.update_configuration(config)
            rospy.loginfo("Supervisor update: risk=%.3f level=%s factor=%.2f target_speed=%.3f",
                          self.latest_risk, level, factor, target_speed)
        except Exception as e:
            rospy.logwarn("Failed to update dynamic parameters: %s", str(e))

        self.active_level = level
        self.active_factor = factor

    def restore_baseline(self):
        rospy.loginfo("Restoring baseline speed before shutdown.")

        try:
            if self.planner.lower() == "dwa":
                self.client.update_configuration({
                    "max_vel_x": self.base_speed,
                    "max_vel_trans": self.base_speed,
                    "acc_lim_x": 0.80,
                    "acc_lim_trans": 0.10,
                })
            else:
                self.client.update_configuration({
                    "max_vel_x": self.base_speed,
                    "acc_lim_x": 0.70,
                })
        except Exception:
            pass

    def spin(self):
        rate = rospy.Rate(self.update_rate)

        while not rospy.is_shutdown():
            now = rospy.Time.now()
            level, factor = self.compute_level(self.latest_risk)

            if level in ["HIGH", "VERY_HIGH"]:
                self.hold_until = now + rospy.Duration(self.hold_time)

            if now < self.hold_until and self.active_level in ["HIGH", "VERY_HIGH"]:
                level = self.active_level
                factor = self.active_factor

            if level != self.last_level:
                self.apply_speed(level, factor)
                self.last_level = level

            target_speed = max(self.min_speed, self.base_speed * factor)

            self.level_pub.publish(String(level))
            self.speed_pub.publish(Float32(target_speed))
            self.factor_pub.publish(Float32(factor))
            self.risk_pub.publish(Float32(self.latest_risk))

            status = "risk={:.3f}, level={}, factor={:.2f}, target_speed={:.3f}".format(
                self.latest_risk, level, factor, target_speed
            )
            self.status_pub.publish(String(status))

            rate.sleep()


if __name__ == "__main__":
    node = SafetyVelocitySupervisor()
    node.spin()
