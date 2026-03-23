import torch
import os
import sys
from pathlib import Path

# 添加 PointNetGPD 路径
POINTNET_GPD_PATH = "/home/diyuanqiongyu/clean_ws/src/PointNetGPD/PointNetGPD"
sys.path.insert(0, POINTNET_GPD_PATH)

def load_model(model_path=None):
    if model_path is None:
        model_path = "/home/diyuanqiongyu/clean_ws/src/PointNetGPD/PointNetGPD/assets/learned_models/my_exp_latest.pth"
    
    if not os.path.exists(model_path):
        print(f"⚠️ 模型文件不存在: {model_path}")
        model_dir = "/home/diyuanqiongyu/clean_ws/src/PointNetGPD/PointNetGPD/assets/learned_models"
        models = list(Path(model_dir).glob("my_exp_epoch*.pth"))
        if models:
            model_path = str(models[-1])
            print(f"✅ 找到模型: {model_path}")
        else:
            print(f"❌ 未找到任何模型文件")
            return None
    
    checkpoint = torch.load(model_path, map_location='cpu')
    
    if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
        print(f"✅ 加载 checkpoint (epoch {checkpoint.get('epoch', '?')})")
        
        # 导入 PointNet 模型
        from model.pointnet import PointNetCls
        
        # 创建模型（参数需要和训练时一致）
        grasp_points_num = 750
        point_channel = 3
        model = PointNetCls(num_points=grasp_points_num, input_chann=point_channel, k=2)
        
        # 加载权重
        model.load_state_dict(checkpoint['model_state_dict'])
        model.eval()
        print(f"✅ 模型加载成功: {model_path}")
        return model
    else:
        model = checkpoint
        model.eval()
        print(f"✅ 模型加载成功: {model_path}")
        return model
