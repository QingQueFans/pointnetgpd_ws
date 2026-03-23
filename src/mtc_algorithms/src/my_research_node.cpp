#include <rclcpp/rclcpp.hpp>
#include "mtc_algorithms/my_grasp_stage.h"

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    auto node = std::make_shared<rclcpp::Node>("my_research_node");
    RCLCPP_INFO(node->get_logger(), "My research node started");
    
    // 测试你的 Stage
    auto stage = std::make_shared<mtc_algorithms::MyGraspStage>("test_grasp");
    stage->setObject("test_object");
    
    RCLCPP_INFO(node->get_logger(), "Stage created successfully");
    
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}
