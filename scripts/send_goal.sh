#!/usr/bin/env bash
# Quick CLI helper: send a one-off Nav2 goal without writing a client.
# Usage: ./send_goal.sh <x> <y>
set -euo pipefail

X="${1:?Usage: send_goal.sh <x> <y>}"
Y="${2:?Usage: send_goal.sh <x> <y>}"

ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose \
  "{pose: {header: {frame_id: map}, pose: {position: {x: ${X}, y: ${Y}, z: 0.0}, orientation: {w: 1.0}}}}"
