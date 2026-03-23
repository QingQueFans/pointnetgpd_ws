#!/usr/bin/env python3
"""
点云模拟器 - 基于 ROS2 官方 API
参考：https://docs.ros.org/en/ros2_packages/rolling/api/sensor_msgs_py/sensor_msgs_py.point_cloud2.html
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Header
import numpy as np


class CloudPublisher(Node):
    def __init__(self):
        super().__init__('cloud_publisher')
        self.publisher = self.create_publisher(PointCloud2, '/camera/depth/points', 10)
        self.timer = self.create_timer(2.0, self.publish_cloud)
        self.get_logger().info('📷 点云模拟器已启动，发布话题: /camera/depth/points')

    def publish_cloud(self):
        # 1. 创建 Header
        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = 'world'  # 坐标系，与 TF 保持一致

        # 2. 生成点云数据 (800个随机点)
        num_points = 800
        points = np.random.randn(num_points, 3).astype(np.float32) * 0.15
        points[:, 0] += 0.5   # x 中心 0.5
        points[:, 2] += 0.2   # z 中心 0.2

        # 3. 官方推荐方法：使用 create_cloud_xyz32（最简单）
        # 该方法自动处理 fields 和 point_step [citation:4]
        cloud_msg = point_cloud2.create_cloud_xyz32(header, points)

        # 4. 发布
        self.publisher.publish(cloud_msg)
        self.get_logger().info(f'发布了 {num_points} 个点')


def main():
    rclpy.init()
    node = CloudPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
