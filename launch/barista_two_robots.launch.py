import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():

    # 1. SETUP PATHS    
    pkg_name = 'barista_robot_description'
    pkg_share = get_package_share_directory(pkg_name)
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    xacro_path = os.path.join(pkg_share, 'xacro', 'barista_robot_model.urdf.xacro')
    rviz_path  = os.path.join(pkg_share, 'rviz', 'config.rviz')

    nodes_to_start = []

    # 2. STATIC ENVIRONMENT NODES (Gazebo & RViz)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py'))
    )
    nodes_to_start.append(gazebo)

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_path],
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    nodes_to_start.append(rviz_node)

    # ==========================================
    # 3. ROBOT 1: RICK
    # ==========================================
    
    rick_doc = xacro.process_file(xacro_path, mappings={'robot_name': 'rick', 'robot_color': 'Red'})
    rick_desc_xml = rick_doc.toxml()

    rick_rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher_rick',
        namespace='rick',
        output='screen',
        parameters=[{'robot_description': rick_desc_xml, 'use_sim_time': True}]
    )
    nodes_to_start.append(rick_rsp)

    rick_spawn = TimerAction(
        period=0.0,
        actions=[Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_rick',
            namespace='rick',
            arguments=['-entity', 'rick', '-topic', '/rick/robot_description', '-x', '0.0', '-y', '0.0', '-z', '0.2'],
            output='screen'
        )]
    )
    nodes_to_start.append(rick_spawn)

    rick_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher_rick',
        arguments=['0.0', '0.0', '0', '0', '0', '0', 'world', 'rick/odom'],
        output='screen'
    )
    nodes_to_start.append(rick_tf)

    # ==========================================
    # 4. ROBOT 2: MORTY
    # ==========================================
    
    morty_doc = xacro.process_file(xacro_path, mappings={'robot_name': 'morty', 'robot_color': 'Blue'})
    morty_desc_xml = morty_doc.toxml()

    morty_rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher_morty',
        namespace='morty',
        output='screen',
        parameters=[{'robot_description': morty_desc_xml, 'use_sim_time': True}]
    )
    nodes_to_start.append(morty_rsp)

    morty_spawn = TimerAction(
        period=10.0,
        actions=[Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_morty',
            namespace='morty',
            arguments=['-entity', 'morty', '-topic', '/morty/robot_description', '-x', '1.0', '-y', '1.0', '-z', '0.2'],
            output='screen'
        )]
    )
    nodes_to_start.append(morty_spawn)

    morty_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher_morty',
        arguments=['1.0', '1.0', '0', '0', '0', '0', 'world', 'morty/odom'],
        output='screen'
    )
    nodes_to_start.append(morty_tf)

    return LaunchDescription(nodes_to_start)