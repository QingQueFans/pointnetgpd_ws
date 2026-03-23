cmake_minimum_required(VERSION 3.8)
project(pointnet_grasp_stage)

find_package(ament_cmake REQUIRED)

install(PROGRAMS
  scripts/grasp_demo.py
  scripts/grasp_server.py
  scripts/cloud_simulator.py
  scripts/cloud_ycb.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
