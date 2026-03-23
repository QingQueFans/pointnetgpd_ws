cmake_minimum_required(VERSION 3.8)
project(mtc_algorithms)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(moveit_task_constructor_core REQUIRED)
find_package(moveit_task_constructor_demo REQUIRED)
find_package(moveit2_tutorials REQUIRED)  # ✅ 加上这行！

include_directories(
  include
  ${moveit_task_constructor_core_INCLUDE_DIRS}
)

# ===== 你的算法库 =====
add_library(mtc_algorithms SHARED
  src/target_bias_sampler.cpp
  src/my_grasp_stage.cpp
)

target_include_directories(mtc_algorithms PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
)

target_link_libraries(mtc_algorithms
  ${rclcpp_LIBRARIES}
  ${geometry_msgs_LIBRARIES}
  ${moveit_task_constructor_core_LIBRARIES}
)

ament_target_dependencies(mtc_algorithms
  rclcpp
  geometry_msgs
  moveit_task_constructor_core
)

# ===== 添加 move_group_interface 示例 =====
add_executable(my_move_group_demo
  src/my_move_group_demo.cpp
)

target_include_directories(my_move_group_demo PRIVATE
  ${CMAKE_CURRENT_SOURCE_DIR}/include
  ${moveit_task_constructor_core_INCLUDE_DIRS}
)

target_link_libraries(my_move_group_demo
  ${moveit2_tutorials_LIBRARIES}
  ${rclcpp_LIBRARIES}
)

ament_target_dependencies(my_move_group_demo
  rclcpp
  moveit2_tutorials
)

# ===== 你的研究节点 =====
add_executable(my_research_node
  src/my_research_node.cpp
)

target_include_directories(my_research_node PRIVATE
  ${CMAKE_CURRENT_SOURCE_DIR}/include
  ${moveit_task_constructor_core_INCLUDE_DIRS}
)

target_link_libraries(my_research_node
  mtc_algorithms
  ${moveit_task_constructor_core_LIBRARIES}
  ${moveit_task_constructor_demo_LIBRARIES}
  ${rclcpp_LIBRARIES}
)

ament_target_dependencies(my_research_node
  rclcpp
  moveit_task_constructor_core
  moveit_task_constructor_demo
)

# ===== 安装 =====
install(
  DIRECTORY include/
  DESTINATION include
)

install(
  TARGETS 
    mtc_algorithms 
    my_move_group_demo   # ✅ 加上
    my_research_node
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION lib/${PROJECT_NAME}
)

ament_package()