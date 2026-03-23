"""
PointNetGPD 抓取生成 Stage
用于 MoveIt Task Constructor
"""
import numpy as np
import open3d as o3d
from scipy.spatial.transform import Rotation as R
import torch

class PointNetGraspStage:
    """
    自定义抓取生成 Stage
    使用 PointNetGPD 模型对候选抓取进行评分
    """
    def __init__(self, name: str, model, object_id: str = "target"):
        self.name = name
        self.model = model
        self.object_id = object_id
        self._interfaces = {}
        self._properties = {}
        
        # 存储最佳结果
        self.best_score = 0.0
        self.best_grasp_pose = None
        
        # 全局点云（需要从外部设置）
        self.global_cloud = None
        
    def set_global_cloud(self, cloud):
        """设置全局点云"""
        self.global_cloud = cloud
        
    def setProperty(self, key, value):
        """设置属性"""
        self._properties[key] = value
        
    def getProperty(self, key):
        """获取属性"""
        return self._properties.get(key)
        
    def setInterface(self, name, value):
        """设置输出接口"""
        self._interfaces[name] = value
        
    def getInterface(self, name):
        """获取输出接口"""
        return self._interfaces.get(name)
    
    def get_best_grasp_pose(self):
        """返回最佳抓取位姿（ROS2 格式）"""
        from geometry_msgs.msg import PoseStamped
        from builtin_interfaces.msg import Time
        
        pose = PoseStamped()
        pose.header.frame_id = "world"
        pose.header.stamp = Time(sec=0, nanosec=0)
        
        if self.best_grasp_pose:
            pose.pose.position.x = self.best_grasp_pose.get("position", {}).get("x", 0.5)
            pose.pose.position.y = self.best_grasp_pose.get("position", {}).get("y", 0.0)
            pose.pose.position.z = self.best_grasp_pose.get("position", {}).get("z", 0.2)
            pose.pose.orientation.x = self.best_grasp_pose.get("orientation", {}).get("x", 0.0)
            pose.pose.orientation.y = self.best_grasp_pose.get("orientation", {}).get("y", 0.0)
            pose.pose.orientation.z = self.best_grasp_pose.get("orientation", {}).get("z", 0.0)
            pose.pose.orientation.w = self.best_grasp_pose.get("orientation", {}).get("w", 1.0)
        else:
            pose.pose.position.x = 0.5
            pose.pose.position.y = 0.0
            pose.pose.position.z = 0.2
            pose.pose.orientation.w = 1.0
        
        return pose
    
    def compute(self):
        """
        核心方法：生成候选抓取
        被 MTC 调用
        """
        print(f"🔍 [PointNetGraspStage] 计算抓取...")
        
        # 1. 获取目标物体信息
        obj_id = self.getProperty("object")
        print(f"   目标物体: {obj_id}")
        
        # 2. 生成候选抓取
        candidates = self._generate_candidates()
        
        if not candidates:
            print("   ⚠️ 未生成候选抓取")
            return False
            
        print(f"   生成了 {len(candidates)} 个候选抓取")
        
        # 3. 用模型评分
        scored_grasps = []
        for i, grasp in enumerate(candidates):
            # 提取抓取区域的局部点云
            local_pc = self._extract_local_cloud(grasp, self.global_cloud)
            
            # 模型推理
            if self.model is not None and local_pc is not None and len(local_pc) >= 50:
                try:
                    # 转换为 tensor
                    pc_tensor = torch.from_numpy(local_pc).float()
                    
                    # PointNet 期望形状 [batch, 3, N]
                    # 输入是 [N, 3] -> 需要转置为 [3, N]
                    if pc_tensor.shape[1] == 3:
                        pc_tensor = pc_tensor.transpose(0, 1)
                    else:
                        # 假设是 [N, 3]
                        pc_tensor = pc_tensor.transpose(0, 1)
                    
                    # 添加 batch 维度
                    pc_tensor = pc_tensor.unsqueeze(0)  # [1, 3, N]
                    
                    # 模型推理
                    with torch.no_grad():
                        output, _ = self.model(pc_tensor)
                        score = torch.softmax(output, dim=1)[0, 1].item()
                        
                except Exception as e:
                    print(f"   ⚠️ 推理失败: {e}")
                    score = np.random.random()
            else:
                # 降级：随机分数
                score = np.random.random()
                if len(local_pc) < 50:
                    print(f"   ⚠️ 点云点数不足 ({len(local_pc)}), 使用随机分数")
            
            scored_grasps.append((grasp, score))
            print(f"   候选 {i}: 分数 {score:.3f}")
        
        # 4. 按分数排序
        scored_grasps.sort(key=lambda x: x[1], reverse=True)
        
        # 5. 保存最佳结果
        best_grasp, best_score = scored_grasps[0]
        self.best_score = best_score
        self.best_grasp_pose = best_grasp.get("pose", {})
        
        self.setInterface("grasp_pose", self.best_grasp_pose)
        self.setInterface("score", best_score)
        
        print(f"   ✅ 最佳抓取分数: {best_score:.3f}")
        return True
    def _is_valid_grasp(self, center):
        """检查抓取是否有效（不在物体边缘）"""
        if self.global_cloud is None:
            return True
        distances = np.linalg.norm(self.global_cloud - center, axis=1)
        nearby = distances < 0.05
        return np.sum(nearby) > 10  # 至少10个邻近点

    def _estimate_normal_improved(self, point, cloud, radius=0.05):
        """估计局部法向量（增大半径）"""
        distances = np.linalg.norm(cloud - point, axis=1)
        neighbors = cloud[distances < radius]
        
        if len(neighbors) < 5:
            return np.array([0, 0, 1])
        
        cov = np.cov(neighbors.T)
        eigvals, eigvecs = np.linalg.eig(cov)
        normal = eigvecs[:, np.argmin(eigvals)]
        normal = normal / np.linalg.norm(normal)
        return normal    
    def _generate_candidates(self):
        """基于点云的候选抓取采样（优化版）"""
        candidates = []
        
        if self.global_cloud is None or len(self.global_cloud) < 100:
            return self._fixed_candidates()
        
        points = self.global_cloud
        n_candidates = 100  # 增加候选数量
        
        # 随机采样更多点
        indices = np.random.choice(len(points), min(n_candidates * 2, len(points)), replace=False)
        
        for idx in indices:
            center = points[idx]
            
            # 碰撞检测：检查中心点是否在有效区域
            if not self._is_valid_grasp(center):
                continue
            
            # 估计局部法向量（使用改进版，半径 0.05）
            normal = self._estimate_normal_improved(center, points, radius=0.05)
            
            # 确保方向朝外
            object_center = np.mean(points, axis=0)
            if np.dot(normal, center - object_center) < 0:
                normal = -normal
            
            grasp = self._create_grasp_from_direction(center, normal)
            candidates.append(grasp)
            
            # 生成旋转变体
            if len(candidates) < n_candidates:
                rotated = self._rotate_direction(normal, np.random.uniform(-30, 30))
                candidates.append(self._create_grasp_from_direction(center, rotated))
        
        # 如果候选不足，补全固定位置
        while len(candidates) < n_candidates:
            candidates.extend(self._fixed_candidates())
        
        return candidates[:n_candidates]

    def _estimate_normal(self, point, cloud, radius=0.03):
        """估计局部法向量"""
        # 找邻近点
        distances = np.linalg.norm(cloud - point, axis=1)
        neighbors = cloud[distances < radius]
        
        if len(neighbors) < 5:
            return np.array([0, 0, 1])
        
        # PCA 求法向量
        cov = np.cov(neighbors.T)
        eigvals, eigvecs = np.linalg.eig(cov)
        normal = eigvecs[:, np.argmin(eigvals)]
        
        # 归一化
        normal = normal / np.linalg.norm(normal)
        return normal

    def _create_grasp_from_direction(self, center, direction):
        """从中心点和方向创建抓取姿态"""
        # 归一化方向
        direction = direction / np.linalg.norm(direction)
        
        # 计算垂直于方向的向量（用于夹爪方向）
        # 简单起见，假设夹爪方向沿 Y 轴
        # 实际应该根据夹爪几何计算
        
        # 构建四元数（简化：用轴角表示）
        # 这里假设抓取方向是 approach，夹爪方向是 binormal
        # 简化处理，用方向向量作为姿态
        grasp = {
            "id": 0,
            "pose": {
                "position": {
                    "x": float(center[0]),
                    "y": float(center[1]),
                    "z": float(center[2])
                },
                "orientation": {
                    "x": float(direction[0]),
                    "y": float(direction[1]),
                    "z": float(direction[2]),
                    "w": 0.0  # 简化，实际需要完整四元数
                }
            }
        }
        return grasp

    def _rotate_direction(self, direction, angle_deg):
        """绕随机轴旋转方向向量"""
        angle = np.radians(angle_deg)
        # 随机旋转轴
        axis = np.random.randn(3)
        axis = axis / np.linalg.norm(axis)
        
        # 罗德里格斯旋转公式
        cos = np.cos(angle)
        sin = np.sin(angle)
        cross = np.cross(axis, direction)
        rotated = direction * cos + cross * sin + axis * np.dot(axis, direction) * (1 - cos)
        return rotated / np.linalg.norm(rotated)

    def _fixed_candidates(self):
        """降级：固定位置候选"""
        candidates = []
        for i in range(5):
            grasp = {
                "id": i,
                "pose": {
                    "position": {"x": 0.5, "y": -0.2 + i*0.1, "z": 0.2},
                    "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}
                }
            }
            candidates.append(grasp)
        return candidates
    def _extract_local_cloud(self, grasp, global_cloud):
        """
        从全局点云中提取抓取器区域的点云
        
        Args:
            grasp: 抓取姿态字典
            global_cloud: 全局点云 (Nx3 numpy array)
        
        Returns:
            local_cloud: 抓取器局部坐标系下的点云 (Mx3)
        """
        # 如果没有全局点云，返回随机数据（用于测试）
        if global_cloud is None or len(global_cloud) == 0:
            print("   ⚠️ 无全局点云，使用随机模拟数据")
            return np.random.randn(100, 3)
        
        # 1. 获取抓取位姿
        pos = grasp.get("pose", {})
        center = np.array([pos.get("position", {}).get("x", 0.5),
                           pos.get("position", {}).get("y", 0.0),
                           pos.get("position", {}).get("z", 0.2)])
        
        # 获取方向（四元数）
        quat = pos.get("orientation", {})
        orientation = np.array([quat.get("x", 0.0),
                                quat.get("y", 0.0),
                                quat.get("z", 0.0),
                                quat.get("w", 1.0)])
        
        # 2. 计算抓取器坐标系
        # 使用四元数转换
        rot = R.from_quat([orientation[0], orientation[1], orientation[2], orientation[3]])
        approach = rot.apply(np.array([1, 0, 0]))   # x 轴指向抓取方向
        binormal = rot.apply(np.array([0, 1, 0]))    # y 轴指向手指方向
        minor_normal = rot.apply(np.array([0, 0, 1])) # z 轴为法向
        
        # 3. 定义抓取器区域大小
        gripper_width = 0.1      # 宽度 10cm
        gripper_depth = 0.08     # 深度 8cm
        gripper_height = 0.05    # 高度 5cm
        
        # 4. 将全局点云转换到抓取器局部坐标系
        # 先平移
        pc_translated = global_cloud - center
        
        # 构建旋转矩阵（从全局到局部）
        rot_matrix = np.vstack([approach, binormal, minor_normal]).T
        
        # 旋转到局部坐标系
        pc_local = np.dot(pc_translated, rot_matrix)
        
        # 5. 筛选在抓取器区域内的点
        x_limit = gripper_depth / 2
        y_limit = gripper_width / 2
        z_limit = gripper_height / 2
        
        mask = (np.abs(pc_local[:, 0]) < x_limit) & \
               (np.abs(pc_local[:, 1]) < y_limit) & \
               (np.abs(pc_local[:, 2]) < z_limit)
        
        local_cloud = pc_local[mask]
        
        # 6. 采样到固定点数
        target_points = 1000
        # 7. 确保至少有 50 个点（PointNet 要求）
        if len(local_cloud) < 50:
            print(f"   ⚠️ 抓取区域内只有 {len(local_cloud)} 个点，使用随机模拟数据")
            return np.random.randn(100, 3)
        
        return local_cloud