#include "mtc_algorithms/my_grasp_stage.h"
#include <geometry_msgs/msg/pose.hpp>
#include <moveit/task_constructor/storage.h>

namespace mtc_algorithms {

MyGraspStage::MyGraspStage(const std::string& name) 
    : GeneratePose(name) {
    sampler_ = std::make_shared<TargetBiasSampler>();
    sampler_->setProbabilityRange(0.4, 0.9);
    sampler_->setMaxIterations(1000);
}

void MyGraspStage::setObject(const std::string& object_name) {
    object_name_ = object_name;
}

void MyGraspStage::compute() {
    // 从上游获取物体位姿（暂时用默认值）
    geometry_msgs::msg::Pose object_pose;
    object_pose.orientation.w = 1.0;
    
    auto grasps = sampler_->sampleGrasps(object_name_, object_pose);
    
    for (const auto& grasp : grasps) {
        // 使用完整的命名空间
        spawn(moveit::task_constructor::InterfaceState(), grasp);
    }
}

}
