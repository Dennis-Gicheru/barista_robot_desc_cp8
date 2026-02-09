import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():

    # 1. SETUP PATHS
    pkg_name = 'barista_robot_description'
    pkg_share = get_package_share_directory(pkg_name)

    # Path to Xacro
    xacro_file = os.path.join(pkg_share, 'xacro', 'barista_robot_model.urdf.xacro')

    # Path to RViz Config
    rviz_config_path = os.path.join(pkg_share, 'rviz', 'config.rviz')

    # Path to Gazebo Launch
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    # 2. PROCESS XACRO
    robot_name = 'morty'
    doc = xacro.process_file(xacro_file, mappings={'robot_name': robot_name})
    robot_description_config = doc.toxml()

    # 3. NODES

    # Robot State Publisher
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        namespace=robot_name,
        output='screen',
        parameters=[{
            'robot_description': robot_description_config,
            'use_sim_time': True
        }]
    )

    # Spawn Entity
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', robot_name,
            '-topic', 'robot_description',
            '-x', '0.0', '-y', '0.0', '-z', '0.2'
        ],
        output='screen',
        namespace=robot_name
    )

    # Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py')
        )
    )

    # RViz2 Node 
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path], 
        output='screen',
        namespace=robot_name 
    )

    return LaunchDescription([
        gazebo,
        rsp_node,
        spawn_entity,
        rviz_node
    ])