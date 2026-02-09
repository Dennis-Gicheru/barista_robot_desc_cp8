import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():

    # 1. Path Management
    pkg_share = get_package_share_directory('barista_robot_description')
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')
    
    urdf_path = os.path.join(pkg_share, 'urdf', 'barista_robot_model.urdf')
    rviz_config_path = os.path.join(pkg_share, 'rviz', 'config.rviz')
    
    robot_name = "morty"

    # 2. Gazebo Environment Setup
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py')
        )
    )

    # 3. Robot State Publisher (RSP)
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        namespace=robot_name,
        output='screen',
        parameters=[{
            'robot_description': open(urdf_path).read(),
            'use_sim_time': True,
            'frame_prefix': 'morty/'
        }]
    )

    # 4. Gazebo Entity Spawner
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', robot_name,
            '-file', urdf_path,
            '-x', '0.0', '-y', '0.0', '-z', '0.2'
        ],
        output='screen'
    )

    # 5. RViz Visualization
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path]
    )

    return LaunchDescription([
        # Ensure Gazebo finds the robot meshes
        SetEnvironmentVariable(
            name='GAZEBO_MODEL_PATH', 
            value=os.path.join(pkg_share, '..')
        ),
        gazebo,
        rsp_node,
        spawn_entity,
        rviz_node
    ])