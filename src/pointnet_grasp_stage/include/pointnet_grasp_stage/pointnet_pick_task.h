#pragma once

#include <rclcpp/rclcpp.hpp>
#include <moveit/task_constructor/task.h>
#include <moveit/task_constructor/solvers.h>
#include <moveit/task_constructor/stages.h>
#include <my_grasp_interfaces/srv/get_best_grasp.hpp>

namespace mtc = moveit::task_constructor;

namespace pointnet_pick_task {

class PointNetPickTask {
public:
    PointNetPickTask(const std::string& name);
    ~PointNetPickTask() = default;
    
    bool init(const rclcpp::Node::SharedPtr& node);
    bool plan();
    bool execute();
    
    const mtc::Task& task() const { return task_; }
    
private:
    mtc::Task task_;
    rclcpp::Node::SharedPtr node_;
    rclcpp::Client<my_grasp_interfaces::srv::GetBestGrasp>::SharedPtr client_;
    geometry_msgs::msg::PoseStamped best_grasp_;
    
    bool call_grasp_service();
    void setup_task();
};

} // namespace pointnet_pick_task
