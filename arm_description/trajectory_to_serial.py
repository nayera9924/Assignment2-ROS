#!/usr/bin/env python3
import math
import serial
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory


class TrajectoryToSerial(Node):
    def __init__(self):
        super().__init__("trajectory_to_serial")

        self.declare_parameter("port", "/dev/ttyACM0")
        self.declare_parameter("baudrate", 115200)
        self.declare_parameter("joint1_name", "joint1")
        self.declare_parameter("joint2_name", "joint2")
        self.declare_parameter("j1_offset_deg", 90.0)
        self.declare_parameter("j2_offset_deg", 90.0)
        self.declare_parameter("j1_dir", 1.0)
        self.declare_parameter("j2_dir", 1.0)

        port = self.get_parameter("port").value
        baudrate = int(self.get_parameter("baudrate").value)

        self.j1_name = self.get_parameter("joint1").value
        self.j2_name = self.get_parameter("joint2").value
        self.j1_offset = float(self.get_parameter("j1_offset_deg").value)
        self.j2_offset = float(self.get_parameter("j2_offset_deg").value)
        self.j1_dir = float(self.get_parameter("j1_dir").value)
        self.j2_dir = float(self.get_parameter("j2_dir").value)

        self.last_j1_deg = self.clamp_deg(self.j1_offset)
        self.last_j2_deg = self.clamp_deg(self.j2_offset)

        try:
            self.ser = serial.Serial(port, baudrate, timeout=1.0)
            self.get_logger().info(f"Connected to Arduino on {port} @ {baudrate}")
        except serial.SerialException as e:
            self.get_logger().error(f"Failed to open serial port {port}: {e}")
            raise e

        self.subscription = self.create_subscription(
            JointTrajectory,
            "/arm_controller/joint_trajectory",
            self.trajectory_callback,
            10,
        )

    @staticmethod
    def clamp_deg(angle: float) -> float:
        return max(0.0, min(180.0, angle))

    def rad_to_deg(self, rad: float, offset: float, direction: float) -> float:
        deg = offset + direction * math.degrees(rad)
        return self.clamp_deg(deg)

    def trajectory_callback(self, msg: JointTrajectory):
        if not msg.points:
            return

        name_to_idx = {name: i for i, name in enumerate(msg.joint_names)}
        last_point = msg.points[-1]

        if self.j1_name in name_to_idx:
            idx1 = name_to_idx[self.j1_name]
            if idx1 < len(last_point.positions):
                self.last_j1_deg = self.rad_to_deg(
                    last_point.positions[idx1], self.j1_offset, self.j1_dir
                )

        if self.j2_name in name_to_idx:
            idx2 = name_to_idx[self.j2_name]
            if idx2 < len(last_point.positions):
                self.last_j2_deg = self.rad_to_deg(
                    last_point.positions[idx2], self.j2_offset, self.j2_dir
                )

        line = f"{self.last_j1_deg:.1f},{self.last_j2_deg:.1f}\n"
        try:
            self.ser.write(line.encode("utf-8"))
            self.get_logger().info(f"Sent -> {line.strip()}")
        except serial.SerialException as e:
            self.get_logger().error(f"Serial write failed: {e}")

    def destroy_node(self):
        if hasattr(self, "ser") and self.ser.is_open:
            self.ser.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = TrajectoryToSerial()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()