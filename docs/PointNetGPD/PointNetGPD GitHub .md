conda activate pointnetgpd

# 训练（自动保存checkpoint）
cd ~/clean_ws/src/PointNetGPD/PointNetGPD
python main_1v.py --epoch 10 --mode train --batch-size 16 --gpu 0 --tag my_exp
conda activate pointnetgpd

# 训练（自动保存checkpoint）
cd ~/clean_ws/src/PointNetGPD/PointNetGPD
# Ctrl+C 中断后，下次用这个继续
python main_1v.py --epoch 10 --mode train --batch-size 16 --tag my_exp \
                  --load-model ./assets/learned_models/my_exp_latest.pth
# 改8（可能更快）
python main_1v.py --epoch 10 --mode train --batch-size 8 --tag my_exp \
                  --load-model ./assets/learned_models/my_exp_latest.pth

# 改24（如果内存够）
python main_1v.py --epoch 10 --mode train --batch-size 24 --tag my_exp \
                  --load-model ./assets/learned_models/my_exp_latest.pth

# 测试
python main_1v.py --mode test --batch-size 16 --gpu 0 \
                  --tag my_exp --load-model ./assets/learned_models/my_exp_epoch10.pth
# 查看GPU使用情况
watch -n 1 nvidia-smi

# 查看训练日志
tail -f ./assets/log/my_exp/events.out.tfevents.*  # 如果有TensorBoard

# 查看保存的checkpoint
ls -la ./assets/learned_models/my_exp_*
# tensorboard查看训练效果
conda activate pointnetgpd
cd ~/clean_ws/src/PointNetGPD/PointNetGPD
tensorboard --logdir ./assets/log/
浏览器http://localhost:6006

一开始的版本是不行的我们需要添加很多新东西

✅ 太好了！趁训练时间我们来复盘一下
📊 相比失败版本，我们加了什么？
1. 智能键匹配系统（解决 KeyError）
python
def _find_pc_key_silent(self, obj_pc, obj_grasp):
    """5级匹配策略"""
    # 1. 直接匹配
    if obj_pc in self.d_pc:
        return obj_pc
    # 2. 用grasp键匹配
    if obj_grasp in self.d_pc:
        return obj_grasp
    # 3. 数字匹配（073-b → 073）
    num_match = re.search(r'\d+', obj_pc)
    if num_match:
        num = num_match.group()
        for key in self.d_pc.keys():
            if key.startswith(num):
                return key
    # 4. 模糊匹配（处理 - 和 _）
    # 5. 返回None
2. 预过滤机制（解决无效样本）
python
# 第一阶段：过滤没有点云文件的物体
for obj in all_objects:
    pc_key = self._find_pc_key_silent(obj_pc, obj)
    if pc_key is not None:
        self.object.append(obj)

# 第二阶段：构建有效索引
self.key_mapping = self._build_key_mapping()  # ✅ 先建映射
self.valid_indices = []  # ✅ 再建索引
3. 三层重试机制（解决递归错误）
python
def __getitem__(self, index):
    # 第一层：直接尝试
    result = self._try_get_item(index)
    
    # 第二层：局部重试（前后各50个）
    for offset in range(1, 51):
        # 向前找、向后找
        
    # 第三层：全局随机重试（50次）
    
    # 安全回退：实在找不到才返回默认值
4. 独立的数据集类（解决继承混乱）
python
# 失败版本：
class PointGraspOneViewDataset(PointGraspDataset):  # ❌ 继承太多

# 新版本：
class PointGraspOneViewDataset(BaseGraspDataset):  # ✅ 只继承基础
    def __init__(self, ...):
        super().__init__()  # 只调用基础类初始化
        # 完全独立的初始化逻辑
5. 完整的日志系统
python
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger.info(f"✅ 有效样本: {self.amount}/{total}")
logger.debug(f"物体 {obj} 验证失败")  # 调试信息
logger.error(f"无法找到有效样本")  # 错误信息
6. checkpoint 保存优化
python
def save_checkpoint(state, filename):
    """保存完整训练状态"""
    torch.save({
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'train_loss': train_loss,
        'test_loss': test_loss,
    }, filename)
🎯 关键改进总结
问题	失败版本	新版本
KeyError	直接崩溃	5级匹配+映射表
递归错误	无限递归	循环重试+最大次数
无效样本	导致训练中断	预过滤+安全回退
继承混乱	逻辑耦合	独立初始化
调试困难	没有日志	完整日志系统
恢复训练	只能从头	checkpoint保存
现在训练稳定了，您可以放心去吃饭，回来继续！

相比原版本，我们在 main_1v.py 也加了不少东西：

📊 main_1v.py 的改进
1. 新增命令行参数
python
parser.add_argument('--num-workers', type=int, default=8,
                    help='number of data loading workers (default: 8)')
parser.add_argument('--pin-memory', action='store_true', default=False,
                    help='pin memory for DataLoader')
作用：解决之前的 32 workers 警告

2. 修复LR调度器顺序
python
# 原来（错误顺序）
optimizer.step()
scheduler.step()  # ❌ 每个batch都更新

# 新版本（正确顺序）
for batch_idx, (data, target) in enumerate(loader):
    # ... 训练代码
    optimizer.step()
scheduler.step()  # ✅ 每个epoch结束后更新
3. 完整的checkpoint保存
python
def save_checkpoint(state, filename):
    """保存完整训练状态"""
    torch.save({
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'train_loss': train_loss,
        'test_loss': test_loss,
        'train_acc': train_acc,
        'test_acc': test_acc,
    }, filename)
4. checkpoint加载逻辑
python
if args.load_model:
    checkpoint = torch.load(args.load_model)
    if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
        model.load_state_dict(checkpoint['model_state_dict'])
        optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        start_epoch = checkpoint['epoch'] + 1
5. 详细的训练日志
python
print(f'📊 Epoch {epoch:3d} | '
      f'Train Acc: {train_acc:.4f} Loss: {train_loss:.6f} | '
      f'Test Acc: {test_acc:.4f} Loss: {test_loss:.6f} | '
      f'LR: {optimizer.param_groups[0]["lr"]:.6f}')
6. TensorBoard更多指标
python
logger.add_scalar('train_acc', train_acc, epoch)
logger.add_scalar('train_loss', train_loss, epoch)
logger.add_scalar('test_acc', test_acc, epoch)
logger.add_scalar('test_loss', test_loss, epoch)
logger.add_scalar('learning_rate', optimizer.param_groups[0]['lr'], epoch)
🎯 两个文件的分工
文件	主要负责
dataset.py	数据加载、键匹配、预过滤、重试机制
main_1v.py	训练流程、checkpoint、日志、参数管理
现在两个文件都完善了，训练才能稳定运行！