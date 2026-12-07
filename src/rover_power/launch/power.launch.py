from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    R = 419
    return LaunchDescription([
        Node(package='rover_power', executable='power_node', name='power_node',
             parameters=[
                {'publish_hz': (2.0 + (R % 4))},
             ]
            ),
        # TODO: add health_node
        Node(package='rover_power', executable='health_node', name='health_node'),
        # TODO: add monitor_node, with output='screen' so you can see its prints
        Node(package='rover_power', executable='monitor_node', name='monitor_node', output='screen',
             emulate_tty=True),
    ])
