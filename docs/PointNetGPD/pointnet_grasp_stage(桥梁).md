# 终端1：服务
conda activate pointnetgpd
source ~/clean_ws/install/setup.bash
python ~/clean_ws/src/pointnet_grasp_stage/scripts/grasp_server.py

# 终端2：点云模拟器
conda activate pointnetgpd

python ~/clean_ws/src/pointnet_grasp_stage/scripts/cloud_ycb.py
python ~/clean_ws/src/pointnet_grasp_stage/scripts/cloud_simulator.py

# 终端3：调用服务
source ~/clean_ws/install/setup.bash
ros2 service call /get_best_grasp my_grasp_interfaces/srv/GetBestGrasp