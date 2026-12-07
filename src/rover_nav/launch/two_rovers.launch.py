from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

from launch.actions import GroupAction
from launch_ros.actions import PushROSNamespace

def generate_launch_description():
    nav_dir = PathJoinSubstitution([FindPackageShare('rover_nav'), 'launch'])
    power_dir = PathJoinSubstitution([FindPackageShare('rover_power'), 'launch'])
    return LaunchDescription([
        GroupAction(
            actions=[
                PushROSNamespace('r1'),
                IncludeLaunchDescription(PathJoinSubstitution([nav_dir, 'nav.launch.py'])),
            ]
        ),
        GroupAction(
            actions=[
                PushROSNamespace('r1'),
                IncludeLaunchDescription(PathJoinSubstitution([power_dir, 'power.launch.py'])),
            ]
        ),
        GroupAction(
                    actions=[
                        PushROSNamespace('r2'),
                        IncludeLaunchDescription(PathJoinSubstitution([nav_dir, 'nav.launch.py'])),
                    ]
                ),
                GroupAction(
                    actions=[
                        PushROSNamespace('r2'),
                        IncludeLaunchDescription(PathJoinSubstitution([power_dir, 'power.launch.py'])),
                    ]
                ),
    ])

