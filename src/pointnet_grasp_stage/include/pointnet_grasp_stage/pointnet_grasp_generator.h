#pragma once

#include <moveit/task_constructor/stages/generate_pose.h>
#include <rclcpp/rclcpp.hpp>
#include <my_grasp_interfaces/srv/get_best_grasp.hpp>

namespace pointnet_grasp_stage {

class PointNetGraspGenerator : public moveit::task_constructor::stages::GeneratePose {
public:
    PointNetGraspGenerator(const std::string& name, const rclcpp::Node::SharedPtr& node);
    
    void compute() override;
    
private:
    rclcpp::Node::SharedPtr node_;
    rclcpp::Client<my_grasp_interfaces::srv::GetBestGrasp>::SharedPtr client_;
    geometry_msgs::msg::PoseStamped best_grasp_;
    
    bool call_service();
};

} // namespace pointnet_grasp_stage
