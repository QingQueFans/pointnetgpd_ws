#!/usr/bin/env python3
"""
PointNetGPD + MTC 抓取演示
"""
import rclpy
from rclpy.node import Node
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pointnet_grasp_stage import load_model, PointNetGraspStage

def main():
    print("🚀 启动 PointNetGPD + MTC 抓取演示")
    
    rclpy.init()
    node = Node('grasp_demo')
    
    # 加载你的模型
    print("\n📦 加载模型...")
    model = load_model()
    if model is None:
        print("❌ 模型加载失败，退出")
        return
    
    # 创建 MTC 任务（简化版，模拟）
    print("\n🔧 创建抓取任务...")
    
    # 创建自定义 Stage
    grasp_stage = PointNetGraspStage("generate grasps", model, object_id="target")
    grasp_stage.setProperty("object", "target")
    grasp_stage.setProperty("eef", "hand")
    grasp_stage.setProperty("ik_frame", "panda_hand")
    
    # 执行计算
    print("\n⚙️ 执行抓取计算...")
    success = grasp_stage.compute()
    
    if success:
        best_score = grasp_stage.getInterface("score")
        best_pose = grasp_stage.getInterface("grasp_pose")
        print(f"\n✅ 抓取计算成功！")
        print(f"   最佳分数: {best_score:.3f}")
        print(f"   抓取位置: {best_pose}")
    else:
        print(f"\n❌ 抓取计算失败")
    
    rclpy.shutdown()
    print("\n🏁 演示结束")

if __name__ == "__main__":
    main()
