import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('barista_robot_description')
    urdf_path = os.path.join(pkg_share, 'urdf', 'barista_robot_model.urdf')
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    # 1. Start Gazebo Server/Client
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py'))
    )

    # 2. Define Robots
    robots = [
        {'name': 'rick',  'x': '0.0', 'y': '0.0'},
        {'name': 'morty', 'x': '1.0', 'y': '1.0'}
    ]

    spawn_nodes = []

    for robot in robots:
        name = robot['name']
        
        # Robot State Publisher per robot
        rsp_node = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            namespace=name,
            output='screen',
            parameters=[{
                'robot_description': Command(['xacro ', urdf_path]),
                'frame_prefix': f'{name}/'
            }]
        )

        # Spawner with small delay to prevent race conditions
        spawn_node = TimerAction(
            period=5.0,
            actions=[Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=[
                    '-entity', name,
                    '-topic', f'/{name}/robot_description',
                    '-robot_namespace', name,
                    '-x', robot['x'], '-y', robot['y'], '-z', '0.2'
                ],
                output='screen'
            )]
        )
        
        spawn_nodes.append(rsp_node)
        spawn_nodes.append(spawn_node)

    return LaunchDescription([
        gazebo,
        *spawn_nodes
    ])