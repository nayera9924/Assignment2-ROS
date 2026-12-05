#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class ArmTrajectoryPublisher(Node):
    def __init__(self):
        super().__init__("arm_trajectory_publisher")

        self.publisher_ = self.create_publisher(
            JointTrajectory,
            "/arm_controller/joint_trajectory",
            10,
        )

        self.timer = self.create_timer(1.5, self.publish_trajectory)
        self.published = False

    def publish_trajectory(self):
        if self.published:
            return
        self.published = True

        msg = JointTrajectory()
        msg.joint_names = ["joint1", "joint2", "joint3", "joint4"]

        p1 = JointTrajectoryPoint()
        p1.positions = [0.8, -0.7, 0.7, 0.8]
        p1.time_from_start = Duration(sec=2, nanosec=0)

        p2 = JointTrajectoryPoint()
        p2.positions = [-0.6, -1.0, 0.9, -0.7]
        p2.time_from_start = Duration(sec=4, nanosec=0)

        p3 = JointTrajectoryPoint()
        p3.positions = [0.0, -0.8, 0.8, 0.0]
        p3.time_from_start = Duration(sec=6, nanosec=0)

        msg.points = [p1, p2, p3]

        self.publisher_.publish(msg)
        self.get_logger().info("Sent JointTrajectory (all 4 joints) to /arm_controller/joint_trajectory")


def main(args=None):
    rclpy.init(args=args)
    node = ArmTrajectoryPublisher()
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