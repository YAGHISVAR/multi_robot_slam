#!/usr/bin/env python3

import os
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import GroupAction, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnShutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import PushRosNamespace


def generate_launch_description():
    TURTLEBOT3_MODEL = os.environ['TURTLEBOT3_MODEL']

    number_of_robots = 4
    namespace = 'TB3'
    pose = [[-2, -0.5], [0.5, -2], [2, 0.5], [-0.5, 2]]
    model_folder = 'turtlebot3_' + TURTLEBOT3_MODEL

    # Load model from THIS PACKAGE, NOT /opt
    pkg_path = get_package_share_directory('turtlebot_gz')

    urdf_path = os.path.join(pkg_path, 'models', model_folder, 'model.sdf')

    # Create a writable tmp directory in your workspace
    save_path = os.path.join(pkg_path, 'models', model_folder, 'tmp')
    os.makedirs(save_path, exist_ok=True)

    # Gazebo world from this package
    world = os.path.join(pkg_path, 'worlds', 'turtlebot3_world.world')

    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    use_sim_time = LaunchConfiguration('use_sim_time', default='false')

    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world}.items()
    )

    gzclient_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )

    launch_file_dir = os.path.join(pkg_path, 'launch')

    robot_state_publisher_cmd_list = []
    spawn_turtlebot_cmd_list = []

    for count in range(number_of_robots):
        robot_state_publisher_cmd_list.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(launch_file_dir, 'robot_state_publisher.launch.py')
                ),
                launch_arguments={
                    'use_sim_time': use_sim_time,
                    'frame_prefix': f'{namespace}_{count+1}'
                }.items()
            )
        )

    for count in range(number_of_robots):
        # MODIFY SDF WITH FRAMES
        tree = ET.parse(urdf_path)
        root = tree.getroot()
        for odom_frame_tag in root.iter('odometry_frame'):
            odom_frame_tag.text = f'{namespace}_{count+1}/odom'
        for base_frame_tag in root.iter('robot_base_frame'):
            base_frame_tag.text = f'{namespace}_{count+1}/base_footprint'
        for scan_frame_tag in root.iter('frame_name'):
            scan_frame_tag.text = f'{namespace}_{count+1}/base_scan'

        urdf_modified = '<?xml version="1.0" ?>\n' + ET.tostring(root, encoding='unicode')

        tmp_file = os.path.join(save_path, f'{count+1}.sdf')
        with open(tmp_file, 'w') as file:
            file.write(urdf_modified)

        spawn_turtlebot_cmd_list.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(launch_file_dir, 'multi_spawn_turtlebot3.launch.py')
                ),
                launch_arguments={
                    'x_pose': str(pose[count][0]),
                    'y_pose': str(pose[count][1]),
                    'robot_name': f'{TURTLEBOT3_MODEL}_{count+1}',
                    'namespace': f'{namespace}_{count+1}',
                    'sdf_path': tmp_file
                }.items()
            )
        )

    ld = LaunchDescription()
    ld.add_action(gzserver_cmd)
    ld.add_action(gzclient_cmd)
    ld.add_action(RegisterEventHandler(
        OnShutdown(
            on_shutdown=lambda event, context:
            [os.remove(os.path.join(save_path, f'{count+1}.sdf')) for count in range(number_of_robots)]
        )
    ))

    for count, spawn in enumerate(spawn_turtlebot_cmd_list, start=1):
        ld.add_action(
            GroupAction([
                PushRosNamespace(f'{namespace}_{count}'),
                robot_state_publisher_cmd_list[count-1],
                spawn
            ])
        )

    return ld

