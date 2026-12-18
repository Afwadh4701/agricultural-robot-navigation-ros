#!/usr/bin/env python3

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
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
    rospy.init_node("run_s2e06_dwa_diagonal_rut_crossing")

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)
    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    # Diagonal / rut-crossing route through Scenario 2 uneven sandy terrain.
    # This tests whether DWA can cross the rough region diagonally instead of
    # only following a mostly longitudinal lane path.
    waypoints = [
        (2.0,  -0.70, 0.0),
        (4.0,  -0.50, 0.0),
        (6.0,  -0.20, 0.0),
        (8.0,   0.20, 0.0),
        (10.0,  0.60, 0.0),
        (12.0,  0.45, 0.0),
        (14.0,  0.20, 0.0),
        (16.0,  0.00, 0.0),
    ]

    success_count = 0
    rospy.loginfo("Starting S2E06 DWA diagonal / rut-crossing route.")

    for i, (x, y, yaw) in enumerate(waypoints, start=1):
        rospy.loginfo("Sending waypoint %d/%d: x=%.2f, y=%.2f", i, len(waypoints), x, y)

        client.send_goal(make_goal(x, y, yaw))
        finished = client.wait_for_result(rospy.Duration(120.0))

        if not finished:
            rospy.logwarn("Waypoint %d timed out. Cancelling.", i)
            client.cancel_goal()
            break

        state = client.get_state()
        text = client.get_goal_status_text()

        if state == 3:
            success_count += 1
            rospy.loginfo("Waypoint %d reached.", i)
        else:
            rospy.logwarn("Waypoint %d failed. State=%s Text=%s", i, state, text)
            break

    rospy.loginfo("S2E06 diagonal / rut-crossing route finished: %d/%d waypoints reached.", success_count, len(waypoints))


if __name__ == "__main__":
    main()
