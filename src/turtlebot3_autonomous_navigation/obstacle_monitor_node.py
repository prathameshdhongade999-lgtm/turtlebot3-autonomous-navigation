"""
obstacle_monitor_node.py

Subscribes to the Nav2 local costmap and logs a warning whenever an
obstacle enters within a configurable safety radius of the robot's
current pose. Useful as a lightweight watchdog alongside Nav2's own
recovery behaviors.
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid

SAFETY_RADIUS_M = 0.5
LETHAL_COST = 253  # nav2 costmap "lethal obstacle" threshold


class ObstacleMonitorNode(Node):
    def __init__(self):
        super().__init__('obstacle_monitor_node')
        self.subscription = self.create_subscription(
            OccupancyGrid,
            '/local_costmap/costmap',
            self._costmap_callback,
            10,
        )
        self.get_logger().info(
            f'Obstacle monitor active (safety radius: {SAFETY_RADIUS_M} m)'
        )

    def _costmap_callback(self, msg: OccupancyGrid):
        width = msg.info.width
        resolution = msg.info.resolution
        radius_cells = int(SAFETY_RADIUS_M / resolution)
        center_x, center_y = width // 2, msg.info.height // 2

        for dy in range(-radius_cells, radius_cells + 1):
            for dx in range(-radius_cells, radius_cells + 1):
                x, y = center_x + dx, center_y + dy
                idx = y * width + x
                if 0 <= idx < len(msg.data) and msg.data[idx] >= LETHAL_COST:
                    self.get_logger().warn(
                        f'Obstacle within safety radius at cell ({x},{y})'
                    )
                    return


def main():
    rclpy.init()
    node = ObstacleMonitorNode()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
