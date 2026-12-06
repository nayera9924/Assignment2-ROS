# Robotic Arm ROS 2 + Arduino Serial Bridge
1. Build & Source
Bash
cd ~/mechatronics_ws
chmod +x src/arm_description/scripts/trajectory_to_serial.py
colcon build --packages-select arm_description --symlink-install
source install/setup.bash
2. Check Arduino Port
Bash
ls /dev/ttyACM* /dev/ttyUSB* 2>/dev/null
Upload servo_serial_receiver.ino to the Arduino board (9600 or 115200 baud — match baudrate in launch/node).

3. Launch Simulation, RViz2 & Serial Bridge
Default port (/dev/ttyACM0):


ros2 launch arm_description display.launch.py
Custom port (for example /dev/ttyUSB0):


ros2 launch arm_description display.launch.py serial_port:=/dev/ttyUSB0
4. Test Trajectory Commands
Run the trajectory publisher node:


source ~/mechatronics_ws/install/setup.bash
ros2 run arm_description arm_trajectory_publisher.py
Or publish a single test trajectory from CLI:


ros2 topic pub --once /arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory "{
  joint_names: ['joint1', 'joint2', 'joint3', 'joint4'],
  points: [
    {
      positions: [0.5, -0.5, 0.0, 0.0],
      time_from_start: {sec: 2, nanosec: 0}
    },
    {
      positions: [0.0, 0.0, 0.0, 0.0],
      time_from_start: {sec: 4, nanosec: 0}
    }
  ]
}"
