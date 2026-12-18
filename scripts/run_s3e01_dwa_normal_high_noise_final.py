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
    rospy.init_node("run_s3e01_dwa_normal_high_noise_final")

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)
    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    # Final Scenario 3 official route:
    # controlled zig-zag through the yellow soft-sand/rutted region.
    # y values stay safely inside the sandy patch and away from irrigation boundaries.
    waypoints = [
        (2.0,   0.00, 0.0),
        (3.5,   0.15, 0.0),
        (5.0,  -0.20, 0.0),
        (6.5,   0.25, 0.0),
        (8.0,  -0.25, 0.0),
        (9.5,   0.20, 0.0),
        (11.0, -0.20, 0.0),
        (12.5,  0.15, 0.0),
        (14.0, -0.10, 0.0),
        (15.2,  0.05, 0.0),
        (16.3,  0.00, 0.0),
        (17.2,  0.00, 0.0),
        (18.5,  0.00, 0.0),
    ]

    success_count = 0
    rospy.loginfo("Starting S3E01 DWA final soft-sand zig-zag route.")

    for i, (x, y, yaw) in enumerate(waypoints, start=1):
        rospy.loginfo("Sending waypoint %d/%d: x=%.2f, y=%.2f", i, len(waypoints), x, y)

        client.send_goal(make_goal(x, y, yaw))
        finished = client.wait_for_result(rospy.Duration(180.0))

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

    rospy.loginfo("S3E01 DWA final full-exit soft-sand zig-zag route finished: %d/%d waypoints reached.", success_count, len(waypoints))


if __name__ == "__main__":
    main()
