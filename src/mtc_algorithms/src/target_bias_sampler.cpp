#include "mtc_algorithms/target_bias_sampler.h"
#include <cmath>

namespace mtc_algorithms {

TargetBiasSampler::TargetBiasSampler() : gen_(rd_()), dis_(0.0, 1.0) {}

void TargetBiasSampler::setProbabilityRange(double p_min, double p_max) {
    p_min_ = p_min;
    p_max_ = p_max;
}

void TargetBiasSampler::setMaxIterations(int max_itr) {
    max_itr_ = max_itr;
}

double TargetBiasSampler::computeAdaptiveThreshold(int current_itr) {
    double ps = computeSuccessRatio();
    return p_max_ - (p_max_ - p_min_) * 
           (static_cast<double>(current_itr) / max_itr_) * ps;
}

double TargetBiasSampler::computeSuccessRatio() {
    if (total_samples_ == 0) return 0.5;
    return static_cast<double>(successful_samples_) / total_samples_;
}

std::vector<geometry_msgs::msg::Pose> 
TargetBiasSampler::sampleGrasps(const std::string& object_id,
                                const geometry_msgs::msg::Pose& object_pose) {
    std::vector<geometry_msgs::msg::Pose> grasps;
    
    double angle_delta = M_PI / 12;
    for (double angle = 0; angle < 2*M_PI; angle += angle_delta) {
        geometry_msgs::msg::Pose grasp = object_pose;
        grasp.orientation.w = cos(angle/2);
        grasp.orientation.z = sin(angle/2);
        
        double pa = computeAdaptiveThreshold(total_samples_);
        double p = dis_(gen_);
        
        if (p < pa) {
            grasps.push_back(grasp);
            successful_samples_++;
        } else {
            grasps.push_back(grasp);
        }
        total_samples_++;
    }
    return grasps;
}

}  // namespace mtc_algorithms
