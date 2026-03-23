#include <rclcpp/rclcpp.hpp>
#include <moveit/task_constructor/task.h>
#include <moveit/task_constructor/solvers/pipeline_planner.h>
#include <moveit/task_constructor/solvers/joint_interpolation.h>
#include <moveit/task_constructor/stages/current_state.h>
#include <moveit/task_constructor/stages/move_to.h>
#include <moveit/task_constructor/stages/move_relative.h>
#include <moveit/task_constructor/stages/generate_pose.h>
#include <moveit/robot_model_loader/robot_model_loader.h>
#include <std_srvs/srv/trigger.hpp>
#include <ament_index_cpp/get_package_share_directory.hpp>
#include <fstream>

using namespace moveit::task_constructor;

class PointNetGraspStage : public stages::GeneratePose {
public:
    PointNetGraspStage(const std::string& name, const rclcpp::Node::SharedPtr& node)
        : GeneratePose(name), node_(node) {
        client_ = node_->create_client<std_srvs::srv::Trigger>("/get_best_grasp");
        if (!client_->wait_for_service(std::chrono::seconds(5))) {
            RCLCPP_ERROR(node_->get_logger(), "PointNetGrasp service not available");
        } else {
            RCLCPP_INFO(node_->get_logger(), "✅ Connected to PointNetGrasp service");
        }
    }
    
    void compute() override {
        auto request = std::make_shared<std_srvs::srv::Trigger::Request>();
        auto future = client_->async_send_request(request);
        
        if (future.wait_for(std::chrono::seconds(10)) == std::future_status::ready) {
            auto response = future.get();
            if (response->success) {
                // 从消息中解析位姿（需要自定义解析）
                geometry_msgs::msg::PoseStamped pose;
                pose.header.frame_id = "world";
                pose.pose.position.x = 0.5;
                pose.pose.position.y = 0.0;
                pose.pose.position.z = 0.2;
                pose.pose.orientation.w = 1.0;
                setPose(pose);
                markSuccess();
                return;
            }
        }
        markFailure();
    }
    
private:
    rclcpp::Node::SharedPtr node_;
    rclcpp::Client<std_srvs::srv::Trigger>::SharedPtr client_;
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    auto node = rclcpp::Node::make_shared("pointnet_mtc_demo");
    
    // 加载机器人模型
    std::string urdf_path = ament_index_cpp::get_package_share_directory("moveit_resources_panda_description") + "/urdf/panda.urdf";
    std::string srdf_path = ament_index_cpp::get_package_share_directory("moveit_resources_panda_moveit_config") + "/config/panda.srdf";
    
    std::ifstream urdf_file(urdf_path);
    std::string urdf_content((std::istreambuf_iterator<char>(urdf_file)), std::istreambuf_iterator<char>());
    std::ifstream srdf_file(srdf_path);
    std::string srdf_content((std::istreambuf_iterator<char>(srdf_file)), std::istreambuf_iterator<char>());
    
    node->declare_parameter("robot_description", "");
    node->declare_parameter("robot_description_semantic", "");
    node->set_parameter(rclcpp::Parameter("robot_description", urdf_content));
    node->set_parameter(rclcpp::Parameter("robot_description_semantic", srdf_content));
    
    robot_model_loader::RobotModelLoader loader(node);
    auto robot_model = loader.getModel();
    
    // 创建 MTC 任务
    Task task("pointnet_pick_task");
    task.setRobotModel(robot_model);
    task.setProperty("group", "panda_arm");
    task.setProperty("eef", "hand");
    task.setProperty("ik_frame", "hand_tcp");
    
    auto ik_solver = std::make_shared<solvers::JointInterpolationPlanner>();
    auto planner = std::make_shared<solvers::PipelinePlanner>(node);
    
    // Stage 1: 当前状态
    task.add(std::make_unique<stages::CurrentState>("current state"));
    
    // Stage 2: 生成抓取位姿
    task.add(std::make_unique<PointNetGraspStage>("generate grasp", node));
    
    // Stage 3: 移动到抓取点
    auto move_to = std::make_unique<stages::MoveTo>("move to grasp", ik_solver);
    move_to->setGroup("panda_arm");
    move_to->setProperty("goal", "pose");
    task.add(std::move(move_to));
    
    // Stage 4: 闭合夹爪
    auto close = std::make_unique<stages::MoveTo>("close gripper", planner);
    close->setGroup("hand");
    close->setProperty("goal", "closed");
    task.add(std::move(close));
    
    // Stage 5: 提起物体
    auto lift = std::make_unique<stages::MoveRelative>("lift", planner);
    lift->setProperty("direction", std::vector<double>{0, 0, 0.1});
    task.add(std::move(lift));
    
    // 初始化并规划
    try {
        task.init();
        RCLCPP_INFO(node->get_logger(), "✅ Task initialized");
    } catch (const InitStageException& e) {
        RCLCPP_ERROR_STREAM(node->get_logger(), "Init failed: " << e);
        return 1;
    }
    
    if (task.plan()) {
        RCLCPP_INFO(node->get_logger(), "✅ Planning succeeded");
        task.execute();
    } else {
        RCLCPP_ERROR(node->get_logger(), "❌ Planning failed");
    }
    
    rclcpp::shutdown();
    return 0;
}
