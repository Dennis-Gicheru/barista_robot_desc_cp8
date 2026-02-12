import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():

    # ========================================================================
    # 1. SETUP PATHS
    # ========================================================================
    pkg_name = 'barista_robot_description'
    pkg_share = get_package_share_directory(pkg_name)

    # File Names
    xacro_file_name = 'barista_robot_model.urdf.xacro'
    rviz_file_name  = 'config.rviz' 

    # Full Paths
    xacro_path = os.path.join(pkg_share, 'xacro', xacro_file_name)
    rviz_path  = os.path.join(pkg_share, 'rviz', rviz_file_name)
    
    # Gazebo Path
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    # ========================================================================
    # 2. DEFINE THE FLEET
    # ========================================================================
    robots = [
        {'name': 'rick',  'x': '0.0', 'y': '0.0', 'z': '0.2', 'delay': 0.0},
        {'name': 'morty', 'x': '1.0', 'y': '1.0', 'z': '0.2', 'delay': 2.0} # 2s delay is usually enough
    ]

    # Initialize list of nodes
    nodes_to_start = []

    # ========================================================================
    # 3. STATIC NODES (Gazebo & RViz)
    # ========================================================================
    
    # Start Gazebo Environment
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py')
        )
    )
    nodes_to_start.append(gazebo)

    # Start RViz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_path],
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    nodes_to_start.append(rviz_node)

    # ========================================================================
    # 4. ROBOT GENERATION LOOP
    # ========================================================================
    for robot in robots:
        
        # A. Process Xacro
    
        doc = xacro.process_file(xacro_path, mappings={'robot_name': robot['name']})
        robot_desc_xml = doc.toxml()

        # B. Robot State Publisher
        
        rsp_node = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name=f"robot_state_publisher_{robot['name']}",
            namespace=robot['name'],
            output='screen',
            parameters=[{
                'robot_description': robot_desc_xml,
                'use_sim_time': True
            }]
        )

        # C. Spawn Entity (with Timer)
        # The TimerAction delays the spawning of the second robot
        spawn_node = TimerAction(
            period=robot['delay'],
            actions=[Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                name=f"spawn_{robot['name']}",
                namespace=robot['name'],
                arguments=[
                    '-entity', robot['name'],
                    '-topic', 'robot_description', # Looks for /<namespace>/robot_description
                    '-x', robot['x'], 
                    '-y', robot['y'], 
                    '-z', robot['z']
                ],
                output='screen'
            )]
        )

        static_tf_node = Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name=f"static_transform_publisher_{robot['name']}",
            arguments=[
                robot['x'], robot['y'], '0', '0', '0', '0', # X, Y, Z, Roll, Pitch, Yaw
                'world',                   # Parent Frame (Global)
                f"{robot['name']}/odom"    # Child Frame (Local)
            ],
            output='screen'
        )

        nodes_to_start.append(static_tf_node)
        nodes_to_start.append(rsp_node)
        nodes_to_start.append(spawn_node)

    return LaunchDescription(nodes_to_start)