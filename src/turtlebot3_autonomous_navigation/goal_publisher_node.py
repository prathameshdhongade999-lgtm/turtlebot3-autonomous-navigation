"""
goal_publisher_node.py

Sends a navigation goal to the Nav2 stack via its action client
(NavigateToPose) and reports progress/result.

Usage:
    ros2 run turtlebot3_autonomous_navigation goal_publisher_node --x 2.0 --y 1.5
"""

import argparse
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped


class GoalPublisherNode(Node):
    def __init__(self, x: float, y: float, yaw: float = 0.0):
        super().__init__('goal_publisher_node')
        self._x, self._y, self._yaw = x, y, yaw
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

    def send_goal(self):
        self.get_logger().info(f'Waiting for Nav2 action server...')
        self._client.wait_for_server()

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = self._build_pose_stamped()

        self.get_logger().info(f'Sending goal: x={self._x}, y={self._y}')
        send_goal_future = self._client.send_goal_async(
            goal_msg, feedback_callback=self._feedback_cb
        )
        send_goal_future.add_done_callback(self._goal_response_cb)

    def _build_pose_stamped(self) -> PoseStamped:
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = self._x
        pose.pose.position.y = self._y
        pose.pose.orientation.w = 1.0  # yaw=0 quaternion; extend for arbitrary yaw
        return pose

    def _feedback_cb(self, feedback_msg):
        remaining = feedback_msg.feedback.distance_remaining
        self.get_logger().info(f'Distance remaining: {remaining:.2f} m')

    def _goal_response_cb(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected by Nav2 action server.')
            return
        self.get_logger().info('Goal accepted, navigating...')
        goal_handle.get_result_async().add_done_callback(self._result_cb)

    def _result_cb(self, future):
        result = future.result().result
        self.get_logger().info(f'Navigation finished: {result}')
        rclpy.shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--x', type=float, required=True)
    parser.add_argument('--y', type=float, required=True)
    parser.add_argument('--yaw', type=float, default=0.0)
    args, _ = parser.parse_known_args(sys.argv[1:])

    rclpy.init()
    node = GoalPublisherNode(args.x, args.y, args.yaw)
    node.send_goal()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
