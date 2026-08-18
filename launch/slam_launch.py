"""Launch slam_toolbox for online mapping while driving the robot."""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    slam_toolbox_dir = get_package_share_directory('slam_toolbox')
    pkg_share = get_package_share_directory('turtlebot3_autonomous_navigation')

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(slam_toolbox_dir, 'launch', 'online_async_launch.py')
        ),
        launch_arguments={
            'params_file': os.path.join(pkg_share, 'config', 'slam_toolbox_params.yaml')
        }.items(),
    )

    return LaunchDescription([slam_launch])
