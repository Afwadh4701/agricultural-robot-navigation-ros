#!/usr/bin/env python3

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from actionlib_msgs.msg import GoalStatus
from tf.transformations import quaternion_from_euler


def make_goal(x, y, yaw=1.5708):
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


def send_waypoint(client, x, y, index):
    rospy.loginfo(
        "Sending S1E11 full soft-sand crossing waypoint %d: x=%.2f, y=%.2f",
        index, x, y
    )

    client.send_goal(make_goal(x, y))
    client.wait_for_result()

    state = client.get_state()

    if state == GoalStatus.SUCCEEDED:
        rospy.loginfo(
            "S1E11 waypoint %d reached: x=%.2f, y=%.2f",
            index, x, y
        )
        return True

    rospy.logwarn(
        "S1E11 waypoint %d failed/aborted. State=%s",
        index, str(state)
    )
    return False


def main():
    rospy.init_node("run_s1e11_full_soft_sand_crossing")

    rospy.loginfo("S1E11 full soft-sand field crossing test")
    rospy.loginfo("Expected start pose: x=8.00, y=-3.40, yaw=1.5708")
    rospy.loginfo("Commanded route: outside left side -> through yellow soft sand -> outside right side")

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)

    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    waypoints = [
        (8.0, -2.80),
        (8.0, -2.20),
        (8.0, -1.60),
        (8.0, -1.00),
        (8.0, -0.40),
        (8.0,  0.20),
        (8.0,  0.80),
        (8.0,  1.40),
        (8.0,  2.00),
        (8.0,  2.60),
        (8.0,  3.40),
    ]

    for i, (x, y) in enumerate(waypoints, start=1):
        ok = send_waypoint(client, x, y, i)
        if not ok:
            rospy.logwarn("S1E11 full soft-sand crossing stopped before final waypoint.")
            return

    rospy.loginfo("S1E11 full soft-sand crossing finished successfully.")


if __name__ == "__main__":
    main()
