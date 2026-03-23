from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='pointnet_grasp_stage',
            executable='grasp_demo',
            name='grasp_demo',
            output='screen',
        ),
    ])
