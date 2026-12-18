#!/usr/bin/env python3

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from nav_msgs.msg import Odometry
from actionlib_msgs.msg import GoalStatus

current_pose = None

def odom_callback(msg):
    global current_pose
    current_pose = msg.pose.pose

def wait_for_pose():
    rate = rospy.Rate(10)
    while not rospy.is_shutdown() and current_pose is None:
        rospy.loginfo_throttle(1.0, "Waiting for /odometry/filtered...")
        rate.sleep()

def make_goal(x, y):
    goal = MoveBaseGoal()
    goal.target_pose.header.frame_id = "odom"
    goal.target_pose.header.stamp = rospy.Time.now()
    goal.target_pose.pose.position.x = x
    goal.target_pose.pose.position.y = y
    goal.target_pose.pose.position.z = 0.0
    goal.target_pose.pose.orientation.w = 1.0
    return goal

def main():
    rospy.init_node("run_s1e01_dense_centerline_waypoints")

    rospy.Subscriber("/odometry/filtered", Odometry, odom_callback)
    wait_for_pose()

    start_x = current_pose.position.x
    start_y = current_pose.position.y

    rospy.loginfo("Start pose: x=%.2f, y=%.2f", start_x, start_y)
    rospy.loginfo("Dense centre-line route: y locked at %.2f", start_y)

    client = actionlib.SimpleActionClient("move_base", MoveBaseAction)
    rospy.loginfo("Waiting for move_base action server...")
    client.wait_for_server()
    rospy.loginfo("Connected to move_base.")

    waypoint_distances = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0]

    for d in waypoint_distances:
        goal_x = start_x + d
        goal_y = start_y

        rospy.loginfo("Sending dense centre-line waypoint %.1f m: x=%.2f, y=%.2f", d, goal_x, goal_y)

        goal = make_goal(goal_x, goal_y)
        client.send_goal(goal)
        finished = client.wait_for_result(rospy.Duration(90.0))

        if not finished:
            client.cancel_goal()
            rospy.logwarn("Waypoint %.1f m timed out.", d)
            return

        state = client.get_state()
        if state != GoalStatus.SUCCEEDED:
            rospy.logwarn("Waypoint %.1f m failed. move_base state: %s", d, state)
            return

        rospy.loginfo("Waypoint %.1f m reached.", d)

    rospy.loginfo("S1E01 dense centre-line waypoint test finished successfully.")

if __name__ == "__main__":
    main()
