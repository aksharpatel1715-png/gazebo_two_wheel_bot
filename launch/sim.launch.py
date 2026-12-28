import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node  # NEW: lets the launch file start ROS 2 programs


def generate_launch_description():
    pkg_dir = get_package_share_directory('two_wheel_bot')
    urdf_path = os.path.join(pkg_dir, 'urdf', 'two_wheel_bot.urdf')
    with open(urdf_path, 'r') as f:
        robot_description = f.read()

    ros_gz_sim_dr = get_package_share_directory('ros_gz_sim')
    gz_launch_path = os.path.join(ros_gz_sim_dr, 'launch', 'gz_sim.launch.py')
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_launch_path),
        launch_arguments={'gz_args': 'empty.sdf -r'}.items(),
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        output='screen',
    )

    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'two_wheel_bot', '-z', '0.1'],
        output='screen',
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'],
        output='screen',
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_robot,
        bridge,
    ])
