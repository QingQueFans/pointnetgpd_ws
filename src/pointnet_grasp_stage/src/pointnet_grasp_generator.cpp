#include "pointnet_grasp_stage/pointnet_grasp_generator.h"

namespace pointnet_grasp_stage {

PointNetGraspGenerator::PointNetGraspGenerator(const std::string& name, const rclcpp::Node::SharedPtr& node)
    : GeneratePose(name), node_(node) {
    
    client_ = node_->create_client<my_grasp_interfaces::srv::GetBestGrasp>("/get_best_grasp");
    if (!client_->wait_for_service(std::chrono::seconds(5))) {
        RCLCPP_ERROR(node_->get_logger(), "PointNetGrasp service not available");
    } else {
        RCLCPP_INFO(node_->get_logger(), "✅ Connected to PointNetGrasp service");
    }
}

bool PointNetGraspGenerator::call_service() {
    auto request = std::make_shared<my_grasp_interfaces::srv::GetBestGrasp::Request>();
    auto future = client_->async_send_request(request);
    
    if (future.wait_for(std::chrono::seconds(10)) == std::future_status::ready) {
        auto response = future.get();
        if (response->success) {
            best_grasp_ = response->grasp_pose;
            RCLCPP_INFO(node_->get_logger(), "✅ Got grasp pose: (%.3f, %.3f, %.3f)",
                best_grasp_.pose.position.x,
                best_grasp_.pose.position.y,
                best_grasp_.pose.position.z);
            return true;
        }
    }
    RCLCPP_ERROR(node_->get_logger(), "Failed to get grasp from PointNetGPD");
    return false;
}

void PointNetGraspGenerator::compute() {
    if (call_service()) {
        setPose(best_grasp_);
    } else {
        geometry_msgs::msg::PoseStamped default_pose;
        default_pose.header.frame_id = "world";
        default_pose.pose.position.x = 0.5;
        default_pose.pose.position.y = 0.0;
        default_pose.pose.position.z = 0.2;
        default_pose.pose.orientation.w = 1.0;
        setPose(default_pose);
        RCLCPP_WARN(node_->get_logger(), "Using default grasp pose");
    }
}

} // namespace pointnet_grasp_stage
