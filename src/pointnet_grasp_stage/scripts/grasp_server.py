#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_srvs.srv import Trigger
from pointnet_grasp_stage import load_model, PointNetGraspStage
import numpy as np
import sensor_msgs_py.point_cloud2 as pc2
from sensor_msgs.msg import PointCloud2


class GraspServer(Node):
    def __init__(self):
        super().__init__('grasp_server')
        
        self.get_logger().info('📦 加载 PointNetGPD 模型...')
        self.model = load_model()
        if self.model is None:
            self.get_logger().error('❌ 模型加载失败')
            return
        
        self.stage = PointNetGraspStage("grasp_stage", self.model)
        self.srv = self.create_service(Trigger, '/get_best_grasp', self.callback)
        
        self.cloud_sub = self.create_subscription(
            PointCloud2,
            '/camera/depth/points',
            self.cloud_callback,
            10
        )
        self.latest_cloud = None
        self.get_logger().info('✅ PointNetGrasp server ready')
    
    def cloud_callback(self, msg):
        try:
            points_list = []
            for p in pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True):
                points_list.append([p[0], p[1], p[2]])
            if points_list:
                self.latest_cloud = np.array(points_list, dtype=np.float32)
                self.get_logger().info(f'✅ 收到点云: {len(self.latest_cloud)} 个点')
        except Exception as e:
            self.get_logger().error(f'点云转换失败: {e}')
    
    def callback(self, request, response):
        self.get_logger().info('收到抓取请求')
        if self.latest_cloud is not None:
            self.stage.set_global_cloud(self.latest_cloud)
            self.get_logger().info(f'✅ 使用真实点云: {len(self.latest_cloud)} 个点')
        
        success = self.stage.compute()
        if success:
            best_pose = self.stage.get_best_grasp_pose()
            response.success = True
            response.message = f"Best grasp score: {self.stage.best_score:.3f}"
            self.get_logger().info(f'✅ 最佳分数: {self.stage.best_score:.3f}')
        else:
            response.success = False
            response.message = "Failed to compute grasp"
        return response


def main():
    rclpy.init()
    node = GraspServer()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
