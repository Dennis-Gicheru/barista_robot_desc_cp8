import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    package_name = 'barista_robot_description'
    pkg_share = get_package_share_directory(package_name)
    
    # 1. Path to Gazebo launch file from gazebo_ros package
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')
    
    # 2. Path to your URDF
    urdf_path = os.path.join(pkg_share, 'urdf', 'barista_robot_model.urdf')

    # 3. Include the Gazebo launch (Starts the Gazebo Server and Client)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py')
        )
    )

    # 4. Robot State Publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', urdf_path])}]
    )

    # 5. Spawn Entity
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'barista_robot', '-topic', 'robot_description', '-z', '0.2'],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher_node,
        spawn_entity_node
    ])