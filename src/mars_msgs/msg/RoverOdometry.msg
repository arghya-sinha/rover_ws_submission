std_msgs/Header header # stamp + frame_id "odom"
int32 rover_id
float32 x # m
float32 y # m
float32 heading # rad, kept between -pi and pi
geometry_msgs/Twist velocity # linear.x in m/s, angular.z in rad/s
