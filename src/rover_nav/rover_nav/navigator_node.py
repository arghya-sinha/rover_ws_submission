import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from rclpy.task import Future

import time
import math

from mars_msgs.action import DriveTo
from mars_msgs.msg import RoverOdometry
from std_msgs.msg import Float32MultiArray, String


class NavigatorDriveTo(Node):

    def __init__(self):
        super().__init__('navigator_node')
        self.action_server = ActionServer(
            self,
            DriveTo,
            'rover/drive_to',
            self.execute_callback
        )

        self.odom_sub = self.create_subscription(
            RoverOdometry,
            'rover/odom',
            self.listener_callback,
            10
        )

        self.health_sub = self.create_subscription(
            String,
            'rover/health',
            self.health_listener,
            10
        )

        self.power_sub = self.create_subscription(
            Float32MultiArray,
            'rover/power',
            self.power_listener,
            10
        )

        self.drive_pub = self.create_publisher(RoverOdometry, 'cmd_vel', 10)

        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.health = '--empty--'
        self.init_battery = -1.0
        self.battery = -1.0
        self.temperature = -1.0

        self.goal_x = 10.0
        self.goal_y = 10.0
        self.tolerance = 0.5

        self.init = 0
        self.req_direction = 0.0

        self.linear_x = 0.0
        self.angular_z = 0.0

        self.counter = 0
        self.rel_diff = 0.0

    def listener_callback(self, odom_msg):
        self.x = odom_msg.x
        self.y = odom_msg.y
        self.heading = odom_msg.heading

    def power_listener(self, power_msg):
        if self.init == 0:
            self.init_battery = power_msg.data[0]
            self.init += 1

        self.battery = power_msg.data[0]
        self.temperature = power_msg.data[1]

    def health_listener(self, health_msg):
        self.health = health_msg.data

    def checkIfReached(self, x_coord, y_coord):
        if (abs(x_coord - self.goal_x) < self.tolerance) and (abs(y_coord - self.goal_y) < self.tolerance): return True
        else: return False

    def control_step(self):
        if self.done_future.done():
            return

        if self.checkIfReached(self.x, self.y) or self.health == 'CRITICAL':
            self.done_future.set_result(True)
            return

        feedback_msg = DriveTo.Feedback()
        print('not reached yet...')
        feedback_msg.distance_remaining = math.dist( (self.x, self.y) , (self.goal_x, self.goal_y) )
        feedback_msg.battery_pct = self.battery
        self.goal_handle.publish_feedback(feedback_msg)
        self.drive_to_goal()


    async def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')

        print(goal_handle.request.x, goal_handle.request.y, goal_handle.request.tolerance)

        self.goal_x = goal_handle.request.x
        self.goal_y = goal_handle.request.y
        self.tolerance = goal_handle.request.tolerance
        self.goal_handle = goal_handle
        self.done_future = Future()

        timer = self.create_timer(0.5, self.control_step)

        await self.done_future

        self.destroy_timer(timer)

        result = DriveTo.Result()
        result.final_error = math.dist((self.x, self.y), (self.goal_x, self.goal_y))
        result.battery_used = self.init_battery - self.battery

        if (self.health == 'CRITICAL'):
            goal_handle.abort()
            result.reached = False
        else: 
            goal_handle.succeed()
            result.reached = True

        return result

    def drive_to_goal(self):
        #set linear_x, angular_z until 
        #calculate self.heading
        self.req_direction = math.atan2((self.goal_y - self.y), (self.goal_x - self.x))

        print(self.req_direction)

        self.rel_diff = self.heading - self.req_direction
        
        #this piece makes sure we dont get a relfex angle between the two vectors
        if (abs(self.rel_diff) > math.pi):
            if self.rel_diff > 0:
                self.rel_diff -= 2*math.pi
            else:
                self.rel_diff += 2*math.pi

        if abs(self.rel_diff) < 0.1:
            self.angular_z = 0.0
        #if (self.rel_diff >= 0.05 and self.rel_diff <= 1.57):
        #    self.angular_z = -self.rel_diff/5
        #elif (self.rel_diff <= -0.05 and self.rel_diff >= -1.57):
        #    self.angular_z = 0.5
        else: self.angular_z = 0.2


        if abs(self.rel_diff > 0.2):
            self.linear_x = 0.0
        elif ((self.health == 'OVERHEAT') or (self.health == 'CRITICAL')):
            self.linear_x = 0.0
        elif (self.health == 'HEALTHY'):
            self.linear_x = 1.0
        elif (self.health == 'WARNING'):
            self.linear_x = 0.5
        else:
            self.linear_x = 0.0

        data = RoverOdometry()
        data.header.stamp = self.get_clock().now().to_msg() #earlier this was data.header and that gave an error
        data.rover_id = 419
        data.velocity.linear.x = round(self.linear_x, 2)
        data.velocity.angular.z = round(self.angular_z, 5)
        print(data.velocity.linear.x, data.velocity.angular.z)
        self.drive_pub.publish(data)
        self.get_logger().info(f'Publishing: "{data.velocity.linear}" and {data.velocity.angular}')


def main(args=None):
    rclpy.init(args=args)

    navigator_node = NavigatorDriveTo()

    try:
        rclpy.spin(navigator_node)
    except KeyboardInterrupt:
        pass
    finally: 
        navigator_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
