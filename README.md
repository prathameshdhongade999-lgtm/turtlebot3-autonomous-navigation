# TurtleBot3 Autonomous Navigation

Autonomous navigation pipeline for the TurtleBot3 mobile robot, built on **ROS2 + Nav2**. Covers the full stack: SLAM mapping, AMCL localization, global/local path planning, and dynamic obstacle avoidance — validated in Gazebo simulation and on real hardware.

**Status:** Ongoing

## Overview

This project implements a complete "point A to point B, safely, without a pre-built map assumption failing you" navigation loop for a differential-drive robot:

1. **Mapping (SLAM)** — drive/teleop the robot around an unknown space, build an occupancy grid map using `slam_toolbox`.
2. **Localization (AMCL)** — once a map exists, use Adaptive Monte Carlo Localization to estimate the robot's pose within that map from laser scan + odometry data.
3. **Path Planning (Nav2)** — given a goal pose, the Nav2 stack computes a global plan (A*/Dijkstra over the costmap) and a local plan (DWB controller) that actually drives the wheels while dodging anything the global plan didn't know about.
4. **Dynamic Obstacle Avoidance** — the local costmap layer ingests live LiDAR data so the DWB local planner reacts to obstacles that weren't in the static map (a person walking through, a moved chair, etc.).

## Why this architecture

A common beginner mistake is trying to do path planning directly on raw sensor data. Instead, Nav2 separates the problem into layers:

- **Global costmap** = the known static map + inflation (a safety buffer around walls so the planner doesn't hug them).
- **Local costmap** = a small rolling window around the robot, fed by live sensors, that captures what changed since the map was made.
- **Global planner** finds *a* feasible path; the **local planner (controller)** is what actually outputs velocity commands, replanning constantly to follow that path while reacting to the local costmap.

This separation is why Nav2 can handle both "the map is basically right" and "someone just walked in front of the robot" without re-running full SLAM.

## Tech Stack

`ROS2 (Humble)` · `Nav2` · `slam_toolbox` · `Gazebo` · `RViz2` · `AMCL` · `DWB Controller` · `TurtleBot3`

## Package Structure

```
turtlebot3-autonomous-navigation/
├── src/turtlebot3_autonomous_navigation/   # Python ROS2 nodes
│   ├── __init__.py
│   ├── goal_publisher_node.py              # sends nav goals via Nav2 action client
│   └── obstacle_monitor_node.py            # watches local costmap for close obstacles
├── launch/
│   ├── slam_launch.py                      # bring-up: robot + slam_toolbox
│   ├── navigation_launch.py                # bring-up: AMCL + Nav2 stack + saved map
│   └── simulation_launch.py                # Gazebo world + robot spawn
├── config/
│   ├── nav2_params.yaml                    # planner/controller/costmap tuning
│   ├── slam_toolbox_params.yaml
│   └── amcl_params.yaml
├── maps/
│   └── test_environment.yaml               # saved occupancy grid + metadata
├── scripts/
│   └── send_goal.sh                        # CLI helper to publish a one-off nav goal
├── package.xml
├── setup.py
└── README.md
```

## Running it (simulation)

```bash
# 1. Launch Gazebo world + spawn TurtleBot3
ros2 launch turtlebot3_autonomous_navigation simulation_launch.py

# 2. Build a map (first time only)
ros2 launch turtlebot3_autonomous_navigation slam_launch.py
# drive around with teleop, then save the map:
ros2 run nav2_map_server map_saver_cli -f maps/test_environment

# 3. Localize + navigate using the saved map
ros2 launch turtlebot3_autonomous_navigation navigation_launch.py map:=maps/test_environment.yaml

# 4. Send a navigation goal
ros2 run turtlebot3_autonomous_navigation goal_publisher_node --x 2.0 --y 1.5
```

## Results

- Successful autonomous point-to-point navigation validated across multiple test environments (simulated + real TurtleBot3 hardware).
- Dynamic obstacle avoidance verified against both static and moving obstacles introduced mid-run.

## What I'd improve next

- Swap the default DWB local planner for MPPI controller (better performance in tight/dynamic spaces).
- Add a behavior tree customization for recovery behaviors (currently using Nav2 defaults).
