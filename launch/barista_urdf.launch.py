import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('barista_robot_description')
    urdf_file = os.path.join(pkg_share, 'urdf', 'barista_robot_model.urdf')
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    rviz_config_dir = os.path.join(pkg_share, 'rviz', 'config.rviz')
    # Read the URDF file as plain text
    with open(urdf_file, 'r') as infp:
        urdf_content = infp.read()

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py'))
    )

    robots = [
        {'name': 'rick',  'x': '0.0', 'y': '0.0'},
        {'name': 'morty', 'x': '1.0', 'y': '1.0'}
    ]

    spawn_nodes = []

    for robot in robots:
        name = robot['name']
        
        # 1. Namespace Replacement (Essential for plugins)
        robot_desc = urdf_content.replace('robot_namespace_id', name)

       
        robot_desc = robot_desc.replace('link name="', f'link name="{name}/')
        robot_desc = robot_desc.replace('joint name="', f'joint name="{name}/')
        robot_desc = robot_desc.replace('parent link="', f'parent link="{name}/')
        robot_desc = robot_desc.replace('child link="', f'child link="{name}/')
        robot_desc = robot_desc.replace('reference="', f'reference="{name}/')
        robot_desc = robot_desc.replace('<frame_name>laser_scan_link</frame_name>', f'<frame_name>{name}/laser_scan_link</frame_name>')

        # Joint References so the Plugin finds the renamed joints
        robot_desc = robot_desc.replace(
            '<left_joint>wheel_left_joint</left_joint>', 
            f'<left_joint>{name}/wheel_left_joint</left_joint>'
        )
        robot_desc = robot_desc.replace(
            '<right_joint>wheel_right_joint</right_joint>', 
            f'<right_joint>{name}/wheel_right_joint</right_joint>'
        )

        # Base Frame Reference
        robot_desc = robot_desc.replace(
            '<robot_base_frame>base_footprint</robot_base_frame>', 
            f'<robot_base_frame>{name}/base_footprint</robot_base_frame>'
        )

        # Odom Frame to avoid TF conflicts between robots
        robot_desc = robot_desc.replace(
            '<odometry_frame>odom</odometry_frame>', 
            f'<odometry_frame>{name}/odom</odometry_frame>'
        )
        if name == 'rick':
            print("DEBUG: transforming Blue to Red for Rick...")
            
            # Rename the definition and usage from Blue to Red
            robot_desc = robot_desc.replace('material name="blue"', 'material name="red"')

            # Change the color code from Blue (0 0 1 1) to Red (1 0 0 1)
           
            robot_desc = robot_desc.replace('rgba="0 0 1 1"', 'rgba="1 0 0 1"')

            # Step C: Swap the Gazebo tag
            robot_desc = robot_desc.replace('Gazebo/Blue', 'Gazebo/Red')

        # Robot State Publisher
        rsp_node = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            namespace=name,
            output='screen',
            parameters=[{
                'robot_description': robot_desc,
                'use_sim_time': True
            }]
        )

        # Spawner
        spawn_node = TimerAction(
            period=5.0,
            actions=[Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=[
                    '-entity', name,
                    '-topic', f'/{name}/robot_description',
                    '-x', robot['x'], '-y', robot['y'], '-z', '0.2'
                ],
                output='screen'
            )]
        )
        
        spawn_nodes.append(rsp_node)
        spawn_nodes.append(spawn_node)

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
        rviz_node,
        *spawn_nodes
    ])