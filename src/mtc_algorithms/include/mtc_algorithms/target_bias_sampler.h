#pragma once
#include "mtc_algorithms/algorithm_base.h"
#include <random>

namespace mtc_algorithms {

class TargetBiasSampler : public GraspSamplerBase {
public:
    TargetBiasSampler();
    
    std::vector<geometry_msgs::msg::Pose> 
        sampleGrasps(const std::string& object_id,
                     const geometry_msgs::msg::Pose& object_pose) override;
    
    std::string getName() const override { return "目标偏置采样"; }
    
    void setProbabilityRange(double p_min, double p_max);
    void setMaxIterations(int max_itr);
    
private:
    double computeAdaptiveThreshold(int current_itr);
    double computeSuccessRatio();
    
    double p_max_ = 0.9;
    double p_min_ = 0.4;
    int max_itr_ = 1000;
    
    std::random_device rd_;
    std::mt19937 gen_;
    std::uniform_real_distribution<> dis_;
    
    int total_samples_ = 0;
    int successful_samples_ = 0;
};

}  // namespace mtc_algorithms
