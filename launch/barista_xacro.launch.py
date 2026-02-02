import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import xacro

def generate_launch_description():
    pkg_share = get_package_share_directory('barista_robot_description')
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    rviz_config_dir = os.path.join(pkg_share, 'rviz', 'config.rviz')
    # 1. Process the Xacro file
    xacro_file = os.path.join(pkg_share, 'xacro', 'barista_robot_model.urdf.xacro')

    # 'include_laser:=true' to the xacro processor
    doc = xacro.process_file(xacro_file, mappings={'include_laser': 'true'})
    robot_desc = doc.toxml()

    # 2. Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py'))
    )

    # 3. Spawner
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'barista_robot', '-topic', 'robot_description'],
        output='screen'
    )

    # 4. Robot State Publisher
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_desc}]
    )

    # 5. RViz2 
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_dir]
    )

    return LaunchDescription([
        SetEnvironmentVariable(name='GAZEBO_MODEL_PATH', value=[os.path.join(pkg_share, '..')]),
        gazebo,
        node_robot_state_publisher,
        spawn_entity,
        rviz_node
    ])