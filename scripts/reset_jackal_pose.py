#!/usr/bin/env python3

import sys
import math
import rospy
from gazebo_msgs.srv import SetModelState
from gazebo_msgs.msg import ModelState
from geometry_msgs.msg import PoseWithCovarianceStamped, Twist
from actionlib_msgs.msg import GoalID
from nav_msgs.msg import Odometry
from tf.transformations import quaternion_from_euler, euler_from_quaternion
from std_srvs.srv import Empty


def zero_cmd(seconds=2.0):
    pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)
    msg = Twist()
    rate = rospy.Rate(10)
    end_time = rospy.Time.now() + rospy.Duration(seconds)
    while rospy.Time.now() < end_time and not rospy.is_shutdown():
        pub.publish(msg)
        rate.sleep()


def cancel_goal():
    pub = rospy.Publisher("/move_base/cancel", GoalID, queue_size=1, latch=True)
    rospy.sleep(0.5)
    pub.publish(GoalID())
    rospy.loginfo("Cancelled move_base goal.")


def reset_gazebo_pose(x, y, yaw):
    rospy.wait_for_service("/gazebo/set_model_state")
    set_state = rospy.ServiceProxy("/gazebo/set_model_state", SetModelState)

    q = quaternion_from_euler(0, 0, yaw)

    state = ModelState()
    state.model_name = "jackal"
    state.pose.position.x = x
    state.pose.position.y = y
    state.pose.position.z = 0.15
    state.pose.orientation.x = q[0]
    state.pose.orientation.y = q[1]
    state.pose.orientation.z = q[2]
    state.pose.orientation.w = q[3]
    state.twist.linear.x = 0.0
    state.twist.linear.y = 0.0
    state.twist.linear.z = 0.0
    state.twist.angular.x = 0.0
    state.twist.angular.y = 0.0
    state.twist.angular.z = 0.0
    state.reference_frame = "world"

    set_state(state)
    rospy.sleep(0.5)
    set_state(state)
    rospy.loginfo("Gazebo pose forced to x=%.2f, y=%.2f, yaw=%.2f.", x, y, yaw)


def reset_ros_pose_topic(x, y, yaw):
    pub = rospy.Publisher("/set_pose", PoseWithCovarianceStamped, queue_size=10, latch=True)
    rospy.sleep(1.0)

    q = quaternion_from_euler(0, 0, yaw)
    msg = PoseWithCovarianceStamped()
    msg.header.frame_id = "odom"
    msg.pose.pose.position.x = x
    msg.pose.pose.position.y = y
    msg.pose.pose.position.z = 0.0
    msg.pose.pose.orientation.x = q[0]
    msg.pose.pose.orientation.y = q[1]
    msg.pose.pose.orientation.z = q[2]
    msg.pose.pose.orientation.w = q[3]
    msg.pose.covariance = [0.0] * 36

    rate = rospy.Rate(10)
    for _ in range(20):
        msg.header.stamp = rospy.Time.now()
        pub.publish(msg)
        rate.sleep()

    rospy.loginfo("ROS odometry pose forced to x=%.2f, y=%.2f, yaw=%.2f.", x, y, yaw)


def clear_costmaps():
    try:
        rospy.wait_for_service("/move_base/clear_costmaps", timeout=5)
        clear = rospy.ServiceProxy("/move_base/clear_costmaps", Empty)
        clear()
        rospy.loginfo("Costmaps cleared.")
    except Exception as e:
        rospy.logwarn("Could not clear costmaps: %s", e)


def check_pose(target_x, target_y, target_yaw):
    msg = rospy.wait_for_message("/odometry/filtered", Odometry, timeout=10)
    p = msg.pose.pose.position
    q = msg.pose.pose.orientation
    yaw = euler_from_quaternion([q.x, q.y, q.z, q.w])[2]
    yaw_deg = math.degrees(yaw)

    print("FINAL RESET POSE: x=%.2f, y=%.2f, yaw=%.2f rad, yaw=%.1f deg" % (p.x, p.y, yaw, yaw_deg))

    pos_ok = abs(p.x - target_x) < 0.10 and abs(p.y - target_y) < 0.10
    yaw_ok = abs(yaw - target_yaw) < 0.10

    if pos_ok and yaw_ok:
        print("RESET PASS: pose is aligned. Safe to run test.")
    else:
        print("RESET WARNING: pose differs from target. Check before running.")


def main():
    if len(sys.argv) != 4:
        print("Usage: reset_jackal_pose.py x y yaw_rad")
        print("Example: reset_jackal_pose.py 0.0 0.50 0.0")
        sys.exit(1)

    x = float(sys.argv[1])
    y = float(sys.argv[2])
    yaw = float(sys.argv[3])

    rospy.init_node("flexible_reset_jackal_pose")

    cancel_goal()
    zero_cmd(2.0)
    reset_gazebo_pose(x, y, yaw)
    zero_cmd(1.0)
    reset_ros_pose_topic(x, y, yaw)
    zero_cmd(2.0)
    clear_costmaps()
    rospy.sleep(1.0)
    check_pose(x, y, yaw)


if __name__ == "__main__":
    main()
