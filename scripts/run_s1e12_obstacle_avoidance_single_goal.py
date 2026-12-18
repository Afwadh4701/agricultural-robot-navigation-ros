#!/usr/bin/env python3

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from actionlib_msgs.msg import GoalStatus
from tf.transformations import quaternion_from_euler


def make_goal(x, y, yaw=0.0):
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
    rospy.init_node("run_s1e12_obstacle_avoidance_single_goal")

    rospy.loginfo("S1E12 obstacle-avoidance validation")
    rospy.loginfo("Expected start pose: x=0.00, y=0.00, yaw=0.00")
    rospy.loginfo("Temporary blocking obstacle expected near x=8.00, y=0.00")
    rospy.loginfo("Sending single goal beyond obstacle: x=16.00, y=0.00")

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)

    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    client.send_goal(make_goal(16.0, 0.0, 0.0))
    client.wait_for_result()

    state = client.get_state()

    if state == GoalStatus.SUCCEEDED:
        rospy.loginfo("S1E12 obstacle-avoidance goal reached successfully.")
    else:
        rospy.logwarn("S1E12 obstacle-avoidance goal failed/aborted. State=%s", str(state))


if __name__ == "__main__":
    main()
