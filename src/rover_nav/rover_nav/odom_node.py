import rclpy
from rclpy.node import Node

import math

from mars_msgs.msg import RoverOdometry

def minusPiToPi(num):
    if (round(abs(num), 2) <= 3.141): return num
    elif (num > 0): return minusPiToPi(num - 3.14)
    elif (num < 0): return minusPiToPi(num + 3.14)

class Subscriber(Node):

    def __init__(self):
        super().__init__('odom_node')
        self.sub = self.create_subscription(
            RoverOdometry,
            'cmd_vel',
            self.listener_callback,
            10
        )

        self.odom_pub = self.create_publisher(
            RoverOdometry,
            'rover/odom',
            10
        )

        from rcl_interfaces.msg import ParameterDescriptor
        speed_limit_descriptor = ParameterDescriptor(description = 'this sets a speed limit and prints a warning if speed exceeds it')
        odom_hz_descriptor = ParameterDescriptor(description = 'this sets the freq. at which odometer prints')
        rover_id_descriptor = ParameterDescriptor(description = 'unique for each member, last three digits of roll no.')
        
        self.declare_parameter('speed_limit', 2.0, speed_limit_descriptor)
        self.declare_parameter('odom_hz', 1.0, odom_hz_descriptor)
        self.declare_parameter('rover_id', 1, rover_id_descriptor)

        param_speed_limit  = self.get_parameter('speed_limit').get_parameter_value().double_value
        param_odom_freq = self.get_parameter('odom_hz').get_parameter_value().double_value
        param_rover_id = self.get_parameter('rover_id').get_parameter_value().integer_value
        self.get_logger().info(f'speed_limit parameter = {param_speed_limit}')
        self.get_logger().info(f'odom_hz parameter = {param_odom_freq}')
        self.get_logger().info(f'rover_id parameter = {param_rover_id}')

        self.speed_lim = param_speed_limit

        #timer_period = 1
        #self.header.stamp = self.get_clock().now().to_msg()
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.linear_x = 0.0
        self.timer = self.create_timer(param_odom_freq, self.print_msg)

        
    def listener_callback(self, msg): #this function receives and interprets the msg
        self.x += ((msg.velocity.linear.x)*math.cos(self.heading + msg.velocity.angular.z * 0.1 / 2))*0.1 # delta t = 0.1
        self.y += ((msg.velocity.linear.x)*math.sin(self.heading + msg.velocity.angular.z * 0.1 / 2))*0.1
        self.heading += (msg.velocity.angular.z)*0.1
        self.heading = minusPiToPi(self.heading)
        self.linear_x = msg.velocity.linear.x
        #print(round(self.x, 2), round(self.y, 2), round(self.heading, 2))

        
        #self.get_logger().info('I heard: "%s"' % msg.velocity)

    def print_msg(self): #this function prints stuff into the terminal
        #print(round(self.x, 2), round(self.y, 2), round(self.heading, 2))

        data = RoverOdometry()
        data.header.stamp = self.get_clock().now().to_msg()
        data.x = self.x
        data.y = self.y
        data.heading = self.heading
        self.odom_pub.publish(data)

        print(f'x coord = {round(self.x, 2)}, y coord = {round(self.y, 2)}, direction = {round(self.heading, 2)}')

        self.get_logger().info(f'publishing: x coord = {round(self.x, 2)}, y coord = {round(self.y, 2)}, direction = {round(self.heading, 2)}')
        if (self.linear_x > self.speed_lim):
            self.get_logger().warn(f'Velocity_x exceeding {self.speed_lim}m/s at {self.linear_x}')

def main(args=None):
    rclpy.init(args=args)

    odom_subscriber = Subscriber()

    rclpy.spin(odom_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    odom_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
