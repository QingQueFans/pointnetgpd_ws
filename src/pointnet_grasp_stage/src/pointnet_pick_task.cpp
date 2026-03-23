#include "pointnet_grasp_stage/pointnet_pick_task.h"
#include <moveit/task_constructor/solvers/pipeline_planner.h>
#include <moveit/task_constructor/solvers/joint_interpolation.h>
#include <moveit/task_constructor/stages/current_state.h>
#include <moveit/task_constructor/stages/move_to.h>
#include <moveit/task_constructor/stages/move_relative.h>
#include <moveit/task_constructor/stages/generate_pose.h>
#include <moveit/robot_model_loader/robot_model_loader.h>
#include <ament_index_cpp/get_package_share_directory.hpp>
#include <fstream>

namespace pointnet_pick_task {

PointNetPickTask::PointNetPickTask(const std::string& name) : task_(name) {}

bool PointNetPickTask::init(const rclcpp::Node::SharedPtr& node) {
    node_ = node;

    client_ = node_->create_client<my_grasp_interfaces::srv::GetBestGrasp>("/get_best_grasp");
    if (!client_->wait_for_service(std::chrono::seconds(5))) {
        RCLCPP_ERROR(node_->get_logger(), "PointNetGrasp service not available");
        return false;
    }
    RCLCPP_INFO(node_->get_logger(), "✅ Connected to PointNetGrasp service");

    if (!call_grasp_service()) {
        return false;
    }

    // 加载 URDF 和 SRDF
    std::string urdf_path = ament_index_cpp::get_package_share_directory("moveit_resources_panda_description") + "/urdf/panda.urdf";
    std::string srdf_path = ament_index_cpp::get_package_share_directory("moveit_resources_panda_moveit_config") + "/config/panda.srdf";
    
    std::ifstream urdf_file(urdf_path);
    std::string urdf_content((std::istreambuf_iterator<char>(urdf_file)), std::istreambuf_iterator<char>());
    
    std::ifstream srdf_file(srdf_path);
    std::string srdf_content((std::istreambuf_iterator<char>(srdf_file)), std::istreambuf_iterator<char>());

    node_->declare_parameter("robot_description", "");
    node_->declare_parameter("robot_description_semantic", "");
    node_->set_parameter(rclcpp::Parameter("robot_description", urdf_content));
    node_->set_parameter(rclcpp::Parameter("robot_description_semantic", srdf_content));

    node_->declare_parameter("ompl.planning_plugin", "ompl_interface/OMPLPlanner");
    node_->set_parameter(rclcpp::Parameter("ompl.planning_plugin", "ompl_interface/OMPLPlanner"));
    
    node_->declare_parameter("ompl.planner_configs", std::vector<std::string>{"RRTConnect"});
    node_->set_parameter(rclcpp::Parameter("ompl.planner_configs", std::vector<std::string>{"RRTConnect"}));

    robot_model_loader::RobotModelLoader loader(node_);
    auto robot_model = loader.getModel();
    if (!robot_model) {
        RCLCPP_ERROR(node_->get_logger(), "Failed to load robot model");
        return false;
    }

    task_.setRobotModel(robot_model);
    RCLCPP_INFO(node_->get_logger(), "✅ Robot model loaded");

    setup_task();
    return true;
}

bool PointNetPickTask::call_grasp_service() {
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

void PointNetPickTask::setup_task() {
    task_.setProperty("group", "panda_arm");
    task_.setProperty("eef", "hand");
    task_.setProperty("ik_frame", "hand_tcp");

    auto ik_solver = std::make_shared<mtc::solvers::JointInterpolationPlanner>();
    auto planner = std::make_shared<mtc::solvers::PipelinePlanner>(node_);

    task_.add(std::make_unique<mtc::stages::CurrentState>("current state"));

    auto grasp_stage = std::make_unique<pointnet_grasp_stage::PointNetGraspGenerator>("generate grasp", node_);
    task_.add(std::move(grasp_stage));

    auto move_to_grasp = std::make_unique<mtc::stages::MoveTo>("move to grasp", ik_solver);
    move_to_grasp->setGroup("panda_arm");
    move_to_grasp->setProperty("goal", "pose");
    task_.add(std::move(move_to_grasp));

    auto close_gripper = std::make_unique<mtc::stages::MoveTo>("close gripper", planner);
    close_gripper->setGroup("hand");
    close_gripper->setProperty("goal", "closed");
    task_.add(std::move(close_gripper));

    auto lift = std::make_unique<mtc::stages::MoveRelative>("lift", planner);
    lift->setProperty("direction", std::vector<double>{0, 0, 0.1});
    task_.add(std::move(lift));
}

bool PointNetPickTask::plan() {
    try {
        task_.init();
    } catch (const mtc::InitStageException& e) {
        RCLCPP_ERROR_STREAM(node_->get_logger(), "Task init failed: " << e.what());
        return false;
    }
    return static_cast<bool>(task_.plan());
}

bool PointNetPickTask::execute() {
    const auto& solutions = task_.solutions();
    if (solutions.empty()) return false;
    return static_cast<bool>(task_.execute(*solutions.front()));
}

} // namespace pointnet_pick_task
