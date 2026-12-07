from launch import LaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    R = 419
    return LaunchDescription([
        Node(package='rover_nav', executable='drive_node', name='drive_node',
             parameters=[
                 {'max_speed': 3.0}
             ]
            ),
        Node(package='rover_nav', executable='odom_node', name='odom_node', output='screen', emulate_tty=True,
             parameters=[PathJoinSubstitution([
                FindPackageShare('rover_nav'), 'config', 'rover_params.yaml'])
             ]
             #parameters=[
             #    {'speed_limit': (1.5 + 0.25*(R % 5))},
             #    {'rover_id': R},
             #    {'odom_hz': 1.0}
             #]
             ),
        Node(package='rover_nav', executable='navigator_node', name='navigator_node', output='screen', emulate_tty=True,
            )
    ])
