import os
import xacro
from ament_index_python.packages import get_package_share_directory, get_package_prefix
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():

    # 1. SETUP PATHS    
    pkg_name = 'barista_robot_description'
    pkg_share = get_package_share_directory(pkg_name)
    install_dir = get_package_prefix(pkg_name)

    # File Names
    xacro_file_name = 'barista_robot_model.urdf.xacro'
    rviz_file_name  = 'config.rviz' 

    # Full Paths
    xacro_path = os.path.join(pkg_share, 'xacro', xacro_file_name)
    rviz_path  = os.path.join(pkg_share, 'rviz', rviz_file_name)
    
    # Gazebo Path
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')

    # 2. GAZEBO ENVIRONMENT VARIABLES
    # This ensures Gazebo can locate the 3D meshes (.dae/.stl) and plugins (.so)
    gazebo_models_path = os.path.join(pkg_share, 'models')
    
    if 'GAZEBO_MODEL_PATH' in os.environ:
        os.environ['GAZEBO_MODEL_PATH'] = os.environ['GAZEBO_MODEL_PATH'] + \
            ':' + install_dir + '/share' + ':' + gazebo_models_path
    else:
        os.environ['GAZEBO_MODEL_PATH'] = install_dir + \
            "/share" + ':' + gazebo_models_path

    if 'GAZEBO_PLUGIN_PATH' in os.environ:
        os.environ['GAZEBO_PLUGIN_PATH'] = os.environ['GAZEBO_PLUGIN_PATH'] + \
            ':' + install_dir + '/lib'
    else:
        os.environ['GAZEBO_PLUGIN_PATH'] = install_dir + '/lib'

    print("GAZEBO MODELS PATH=="+str(os.environ["GAZEBO_MODEL_PATH"]))
    print("GAZEBO PLUGINS PATH=="+str(os.environ["GAZEBO_PLUGIN_PATH"]))

    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    # 3. THE FLEET
    robots = [
        {'name': 'rick', 'color': 'Red', 'x': '0.0', 'y': '0.0', 'z': '0.2', 'delay': 0.0},
        {'name': 'morty', 'color': 'Blue', 'x': '1.0', 'y': '1.0', 'z': '0.2', 'delay': 7.0} 
    ]

    # Initialize list of nodes
    nodes_to_start = []
   
    # 4. STATIC NODES (Gazebo & RViz)
    gazebo_launch_args = {
        'verbose': 'false',
        'pause': 'false',
    }
    
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments=gazebo_launch_args.items()
    )
    nodes_to_start.append(gazebo)

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_path],
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}] 
    )
    nodes_to_start.append(rviz_node)

    # 5. ROBOT LOOP
    for robot in robots:
        
        # A. Process Xacro
        doc = xacro.process_file(xacro_path, mappings={'robot_name': robot['name'],'robot_color': robot['color']})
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
                'use_sim_time': use_sim_time
            }]
        )

        # C. Spawn Entity 
        spawn_node = TimerAction(
            period=robot['delay'],
            actions=[Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                name=f"spawn_{robot['name']}",
                namespace=robot['name'],
                arguments=[
                    '-entity', robot['name'],
                    '-topic', f'/{robot["name"]}/robot_description', 
                    '-x', robot['x'], 
                    '-y', robot['y'], 
                    '-z', robot['z']
                ],
                output='screen'
            )]
        )

        # D. Static Transform Publisher
        static_tf_node = Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name=f"static_transform_publisher_{robot['name']}",
            arguments=[
                '--x', robot['x'], '--y', robot['y'], '--z', '0.0',
                '--yaw', '0.0', '--pitch', '0.0', '--roll', '0.0',
                '--frame-id', 'world', '--child-frame-id', f"{robot['name']}/odom"
            ],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'
        )

        nodes_to_start.append(static_tf_node)
        nodes_to_start.append(rsp_node)
        nodes_to_start.append(spawn_node)

    return LaunchDescription(nodes_to_start)