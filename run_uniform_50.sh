#!/bin/bash

# 设置颜色输出
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 清空结果文件
> ~/clean_ws/experiment_results.csv
echo "strategy,success,time_ms,timestamp" > ~/clean_ws/experiment_results.csv

echo "开始运行50次均匀采样实验..."
echo "==================================="

success_count=0
fail_count=0

for i in {1..50}
do
    echo -n "[$i/50] 运行中... "
    
    # 运行实验，设置超时时间（根据你的任务调整）
    timeout 30s ros2 launch moveit_task_constructor_demo run.launch.py exe:=my_research_demo strategy:=0 2>&1
    
    # 检查是否成功（查看CSV文件最后一行）
    last_line=$(tail -1 ~/clean_ws/experiment_results.csv)
    if echo "$last_line" | grep -q ",1,"; then
        echo -e "${GREEN}成功${NC}"
        success_count=$((success_count+1))
    else
        echo -e "${RED}失败${NC}"
        fail_count=$((fail_count+1))
    fi
    
    # 等待一下
    sleep 2
done

echo "==================================="
echo "实验完成！"
echo -e "成功: ${GREEN}$success_count${NC}"
echo -e "失败: ${RED}$fail_count${NC}"
tail -20 ~/clean_ws/experiment_results.csv
