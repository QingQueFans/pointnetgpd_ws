#pragma once
#include <geometry_msgs/msg/pose.hpp>
#include <vector>
#include <string>

namespace mtc_algorithms {

class GraspSamplerBase {
public:
    virtual ~GraspSamplerBase() = default;
    virtual std::vector<geometry_msgs::msg::Pose> 
        sampleGrasps(const std::string& object_id,
                     const geometry_msgs::msg::Pose& object_pose) = 0;
    virtual std::string getName() const = 0;
};

}  // namespace mtc_algorithms
