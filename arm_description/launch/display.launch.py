# def generate_launch_description():

#     pkg_path = get_package_share_directory('arm_description')

#     urdf_file = os.path.join(
#         pkg_path,
#         'urdf',
#         'robot.urdf'
#     )

#     with open(urdf_file, 'r') as file:
#         robot_description = file.read()

#     return LaunchDescription([

#         Node(
#             package='robot_state_publisher',
#             executable='robot_state_publisher',
#             parameters=[{
#                 'robot_description': robot_description
#             }]
#         ),

#         Node(
#             package='joint_state_publisher_gui',
#             executable='joint_state_publisher_gui'
#         ),

#         Node(
#             package='rviz2',
#             executable='rviz2'
#         )
#     ])

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    pkg_path = get_package_share_directory('arm_description')

    urdf_path = os.path.join(pkg_path, 'urdf', 'robot.urdf')
    world_path = os.path.join(pkg_path, 'worlds', 'empty.sdf')
    controllers_path = os.path.join(pkg_path, 'config', 'controllers.yaml')

    with open(urdf_path, 'r', encoding='utf-8') as f:
        robot_description = f.read()

    robot_description = robot_description.replace(
        '/home/maria-magdy/ros2_ws/install/arm_description/share/arm_description/config/controllers.yaml',
        controllers_path,
    )

    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', world_path],
        output='screen',
    )

    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen',
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True,
        }],
    )

    spawn_arm = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                arguments=[
                    '-topic', '/robot_description',
                    '-name', 'robotic_arm',
                    '-allow_renaming', 'true',
                ],
                output='screen',
            )
        ],
    )

    jsb_spawner = TimerAction(
        period=5.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['joint_state_broadcaster'],
                output='screen',
            )
        ],
    )

    arm_spawner = TimerAction(
        period=7.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['arm_controller'],
                output='screen',
            )
        ],
    )

    rviz_config = PathJoinSubstitution([
        FindPackageShare('arm_description'),
        'rviz',
        'arm_view.rviz',
    ])

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        gazebo,
        gz_bridge,
        robot_state_publisher,
        spawn_arm,
        jsb_spawner,
        arm_spawner,
        rviz,
    ])