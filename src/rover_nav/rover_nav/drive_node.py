import rclpy
from rclpy.node import Node
import random

from std_msgs.msg import Float32MultiArray, String
from mars_msgs.msg import RoverOdometry

from mars_msgs.srv import SetMode

class Driver_and_setModeService(Node):

    def __init__(self):
        super().__init__('drive_node')
        
        self.pub = self.create_publisher(RoverOdometry, 'cmd_vel', 10)
        
        self.health_sub = self.create_subscription(
            String,
            'rover/health',
            self.listener_callback,
            10
        )

        #super().__init__('set_mode')
        self.srv = self.create_service(SetMode, 'rover/set_mode', self.set_mode_callback)
        
        self.health = '--empty--'
        self.mode = 'AUTO' #it will have to wait for mode to be set externally
        self.linear_x = 0.0
        self.angular_z = 0.0

        self.callback_timer = self.create_timer(0.1, self.decide_and_publish_speed) #10 Hz

        #self.update_timer = self.create_timer(3, self.update) #update values of linear.x and angular.z every 3 sec

        self.declare_parameter('max_speed', 3.0)

        
    def listener_callback(self, health_msg):
        self.health = health_msg.data

    def publisher_callback(self, data):
        self.pub.publish(data)
        self.get_logger().info(f'Publishing: "{data.velocity.linear}" and {data.velocity.angular}')

    #def update(self):
    #    #maxSpeed = self.get_parameter('max_speed').get_parameter_value()
    #    self.linear_x = random.uniform(0.0, 3.0)
    #    self.angular_z = random.uniform(-0.5, 0.5)

    #def tick(self): #this sets up the data object and calls publish function that then publishes the data 
#
 #       #maxSpeed = self.get_parameter('max_speed').get_parameter_value()
  #      #self.linear_x = random.uniform(0.0, maxSpeed)
   #     #self.angular_z = random.uniform(-0.5, 0.5)
#
 #       data = RoverOdometry()
  #      data.velocity.linear.x = round(self.linear_x, 2)
   #     data.velocity.angular.z = round(self.angular_z, 2)
    #    print(data.velocity.linear.x, data.velocity.angular.z)
     #   self.publish(data)
      #  #self.pub.publish(data)
       # #self.get_logger().info(f'Publishing: "{data.velocity.linear}" and {data.velocity.angular}')

    
    def decide_and_publish_speed(self):
        
        if (self.mode == 'AUTO'): 
            if ((self.health == 'OVERHEAT') or (self.health == 'CRITICAL')):
                self.linear_x = 0.0
            elif (self.health == 'HEALTHY'):
                self.linear_x = 1.5
            elif (self.health == 'WARNING'):
                self.linear_x = 0.75

            data = RoverOdometry()
            data.header.stamp = self.get_clock().now().to_msg() #earlier this was data.header and that gave an error
            data.rover_id = 419
            data.velocity.linear.x = round(self.linear_x, 2)
            data.velocity.angular.z = round(self.angular_z, 2)
            print(data.velocity.linear.x, data.velocity.angular.z)
            self.publisher_callback(data)

        elif (self.mode == 'HOLD'): 
            self.linear_x = 0.0

            data = RoverOdometry()
            data.header.stamp = self.get_clock().now().to_msg() #earlier this was data.header and that gave an error
            data.rover_id = 419
            data.velocity.linear.x = round(self.linear_x, 2)
            data.velocity.angular.z = round(self.angular_z, 2)
            print(data.velocity.linear.x, data.velocity.angular.z)
            self.publisher_callback(data)


        #elif (self.mode == 'MISSION'):
            #stop publishing on /cmd_vel --> do nothing
            #navigator drives

        

    def set_mode_callback(self, request, response):
        if (self.health == 'CRITICAL' or self.health == 'OVERHEAT'):
            self.get_logger().info(f"Rover will refuse missions now since health = {self.health}")
            response.accepted = False
            response.reason = f"Rover will refuse missions now since health = {self.health}"
        elif (request.mode == 'AUTO'):
            self.mode = 'AUTO'
            #random driving
            self.decide_and_publish_speed
            response.accepted = True
            response.reason = 'AUTO mode'
        elif (request.mode == 'HOLD'):
            self.mode = 'HOLD'
            # zero vel
            response.accepted = True
            response.reason = 'HOLD mode'
        elif (request.mode == 'MISSION'):
            self.mode = 'MISSION'
            #stop publishing on /cmd_vel so that navigator can drive
            response.accepted = True
            response.reason = 'MISSION mode'

        return response

def main(args=None):
    rclpy.init(args=args)

    publisher_drive = Driver_and_setModeService()

    rclpy.spin(publisher_drive)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    publisher_drive.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
