# tensorboard查看训练效果
conda activate pointnetgpd
cd ~/clean_ws/src/PointNetGPD/PointNetGPD
tensorboard --logdir ./assets/log/
浏览器http://localhost:6006
# 1. 停止当前 TensorBoard (如果在运行)
# 按 Ctrl+C 停止

# 2. 重新启动
conda activate pointnetgpd
cd ~/clean_ws/src/PointNetGPD/PointNetGPD
tensorboard --logdir ./assets/log/ --reload_interval 5

# 3. 浏览器强制刷新
# Ctrl+Shift+R (Windows/Linux)
📊 您的 TensorBoard 应该看到这 5 条曲线！
根据 main_1v.py 的代码，这些指标都会记录：

在 SCALARS 页面，您会看到：
text
□ learn rate     —— 学习率变化（每个epoch更新）
□ test_acc       —— 测试准确率（最关键！）
□ test_loss      —— 测试损失
□ train_acc      —— 训练准确率
□ train_loss     —— 训练损失
您的当前数据（Epoch 0）：
指标	实际值	TensorBoard 应显示
test_acc	62.0%	0.62 ✅
train_acc	58.5%	0.585 ✅
test_loss	0.660	0.66 ✅
train_loss	0.676	0.676 ✅
learn rate	0.005	0.005 ✅
如果有些显示 0，可能是：
刷新浏览器（F5）

检查日志文件：

bash
ls -la ./assets/log/my_exp/
等 Epoch 1 跑完，新数据会覆盖

Epoch 1 结束后，您会看到：
text
Epoch 0: (0.62, 0.585, 0.66, 0.676, 0.005)
Epoch 1: (0.63, 0.61, 0.65, 0.65, 0.005)  ← 第2个点
现在刷新 TensorBoard，应该能看到这些曲线了！

