#!/usr/bin/env python3

import rospy
import actionlib
import math
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from tf.transformations import quaternion_from_euler


def make_goal(x, y, yaw):
    goal = MoveBaseGoal()
    goal.target_pose.header.frame_id = "odom"
    goal.target_pose.header.stamp = rospy.Time.now()

    goal.target_pose.pose.position.x = x
    goal.target_pose.pose.position.y = y
    goal.target_pose.pose.position.z = 0.0

    q = quaternion_from_euler(0.0, 0.0, yaw)
    goal.target_pose.pose.orientation.x = q[0]
    goal.target_pose.pose.orientation.y = q[1]
    goal.target_pose.pose.orientation.z = q[2]
    goal.target_pose.pose.orientation.w = q[3]

    return goal


def main():
    rospy.init_node("run_s1e11_full_soft_sand_crossing_teb_match_dwa")

    rospy.loginfo("S1E11 TEB DWA-matched full soft-sand crossing started.")
    rospy.loginfo("Start should be x=8.00, y=-3.40, yaw=+90 deg.")
    rospy.loginfo("Goal: x=8.00, y=+3.40, yaw=+90 deg.")

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)

    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    goal = make_goal(8.0, 3.4, math.pi / 2.0)

    rospy.loginfo("Sending S1E11 DWA-matched crossing goal: x=8.00, y=+3.40")
    client.send_goal(goal)

    finished = client.wait_for_result(rospy.Duration(180.0))

    if not finished:
        rospy.logwarn("S1E11 DWA-matched crossing timed out. Cancelling goal.")
        client.cancel_goal()
        return

    state = client.get_state()
    result_text = client.get_goal_status_text()

    if state == 3:
        rospy.loginfo("S1E11 DWA-matched soft-sand crossing finished successfully.")
    else:
        rospy.logwarn("S1E11 DWA-matched crossing failed/aborted. State=%s, text=%s", state, result_text)


if __name__ == "__main__":
    main()
