cmake_minimum_required(VERSION 3.8)
project(pointnet_grasp_stage)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# Python 模块安装
ament_python_install_package(${PROJECT_NAME})

# 安装 Python 脚本
install(PROGRAMS
  scripts/grasp_demo.py
  scripts/grasp_server.py
  scripts/cloud_simulator.py
  scripts/cloud_ycb.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
