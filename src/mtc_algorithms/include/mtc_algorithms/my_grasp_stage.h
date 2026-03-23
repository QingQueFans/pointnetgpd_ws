#pragma once
#include <moveit/task_constructor/stages/generate_pose.h>
#include "mtc_algorithms/target_bias_sampler.h"

namespace mtc_algorithms {

class MyGraspStage : public moveit::task_constructor::stages::GeneratePose {
public:
    MyGraspStage(const std::string& name);
    void compute() override;
    void setObject(const std::string& object_name);
private:
    std::shared_ptr<TargetBiasSampler> sampler_;
    std::string object_name_;
};

}
