import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro

def launch_setup(context, *args, **kwargs):
    # --- CONFIGURATION ---
    package_name = 'barista_robot_description'
    # IMPORTANT: Verify your Xacro filename matches this
    xacro_file_name = 'barista_robot_model.urdf.xacro' 
    rviz_config_file = 'config.rviz'
    
    # Define the robots: Name, Spawn Location, and Spawning Delay
    robots = [
        {'name': 'rick',  'x': '0.0', 'y': '0.0', 'z': '0.0', 'delay': 0.0},
        {'name': 'morty', 'x': '1.0', 'y': '1.0', 'z': '0.0', 'delay': 4.0} # 4s delay to prevent race conditions
    ]

    # Get paths
    pkg_path = get_package_share_directory(package_name)
    xacro_path = os.path.join(pkg_path, 'urdf', xacro_file_name)
    rviz_path = os.path.join(pkg_path, 'rviz', rviz_config_file)

    nodes_to_start = []

    # --- ROBOT GENERATION LOOP ---
    for robot in robots:
        # 1. Process Xacro (Dynamic Generation)
        # We pass the 'robot_name' to the xacro file so it can set unique link names if needed
        robot_description_config = xacro.process_file(
            xacro_path, 
            mappings={'robot_name': robot['name']}
        )
        robot_desc_xml = robot_description_config.toxml()

        # 2. Robot State Publisher (Namespaced)
        # Publishes /<robot_name>/robot_description and TF frames prefixed with <robot_name>/
        rsp_node = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            namespace=robot['name'],
            output='screen',
            parameters=[{
                'robot_description': robot_desc_xml,
                'frame_prefix': f"{robot['name']}/" # Crucial for TF tree separation
            }]
        )

        # 3. Spawn Entity
        # We use a TimerAction
        spawn_node = TimerAction(
            period=robot['delay'],
            actions=[Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                namespace=robot['name'], # Helps organize the node graph
                arguments=[
                    '-entity', robot['name'],
                    '-topic', f"/{robot['name']}/robot_description",
                    '-x', robot['x'],
                    '-y', robot['y'],
                    '-z', robot['z']
                ],
                output='screen'
            )]
        )

        nodes_to_start.append(rsp_node)
        nodes_to_start.append(spawn_node)

    # --- VISUALIZATION ---
    # 4. RViz Node (Global)
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_path],
        parameters=[{'use_sim_time': True}]
    )
    nodes_to_start.append(rviz_node)

    return nodes_to_start

def generate_launch_description():
    return LaunchDescription([
        OpaqueFunction(function=launch_setup)
    ])