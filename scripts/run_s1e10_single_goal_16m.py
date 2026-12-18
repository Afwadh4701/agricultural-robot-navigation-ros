#!/usr/bin/env python3

import rospy
import actionlib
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
    rospy.init_node("run_s1e10_single_goal_16m")

    rospy.loginfo("S1E10 single-goal 16 m test started.")
    rospy.loginfo("Target goal: x=16.00, y=0.00, yaw=0.00")

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)

    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    goal = make_goal(16.0, 0.0, 0.0)

    rospy.loginfo("Sending S1E10 single goal: x=16.00, y=0.00")
    client.send_goal(goal)

    finished = client.wait_for_result(rospy.Duration(240.0))

    if not finished:
        rospy.logwarn("S1E10 single-goal test timed out. Cancelling goal.")
        client.cancel_goal()
        return

    state = client.get_state()
    result_text = client.get_goal_status_text()

    if state == 3:
        rospy.loginfo("S1E10 single-goal 16 m test finished successfully.")
    else:
        rospy.logwarn("S1E10 single-goal test failed/aborted. State=%s, text=%s", state, result_text)


if __name__ == "__main__":
    main()
