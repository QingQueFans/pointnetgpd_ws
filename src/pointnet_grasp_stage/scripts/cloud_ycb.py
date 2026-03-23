#!/usr/bin/env python3
"""
YCB 物体点云发布器 - 手动构造 PointCloud2
"""
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2, PointField
from std_msgs.msg import Header
import os
import struct

class YCBCloudPublisher(Node):
    def __init__(self):
        super().__init__('ycb_cloud_publisher')
        self.publisher = self.create_publisher(PointCloud2, '/camera/depth/points', 10)
        
        # 加载 YCB 物体点云
        ycb_path = '/home/diyuanqiongyu/clean_ws/src/PointNetGPD/PointNetGPD/data/ycb_grasp/train/003_cracker_box.npy'
        
        if not os.path.exists(ycb_path):
            self.get_logger().error(f'YCB 文件不存在: {ycb_path}')
            return
        
        points_full = np.load(ycb_path)
        self.get_logger().info(f'✅ 加载 YCB 点云: {len(points_full)} 个点')
        
        # 随机采样到 1000 点
        if len(points_full) > 1000:
            idx = np.random.choice(len(points_full), 1000, replace=False)
            points = points_full[idx]
        else:
            points = points_full
        
        # 平移到相机视野内
        points[:, 0] += 0.5
        points[:, 2] += 0.2
        
        self.points = points.astype(np.float32)
        self.get_logger().info(f'📊 准备发布 {len(self.points)} 个点')
        
        self.timer = self.create_timer(2.0, self.publish_cloud)
        self.get_logger().info('📷 YCB 点云发布器已启动')
    
    def publish_cloud(self):
        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = 'world'
        
        # 手动构造 PointCloud2
        cloud_msg = PointCloud2()
        cloud_msg.header = header
        cloud_msg.height = 1
        cloud_msg.width = len(self.points)
        cloud_msg.is_bigendian = False
        cloud_msg.is_dense = True
        
        # 定义字段
        cloud_msg.fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1),
        ]
        cloud_msg.point_step = 12  # 3 * 4 bytes
        cloud_msg.row_step = cloud_msg.point_step * cloud_msg.width
        
        # 填充数据
        cloud_msg.data = self.points.tobytes()
        
        self.publisher.publish(cloud_msg)
        self.get_logger().info(f'📷 发布 YCB 点云: {len(self.points)} 个点')

def main():
    rclpy.init()
    node = YCBCloudPublisher()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
