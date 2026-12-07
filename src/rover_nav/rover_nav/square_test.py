import rclpy
from rclpy.node import Node
import time 
import math

from std_msgs.msg import Float32MultiArray, String
from mars_msgs.msg import RoverOdometry

def minusPiToPi(num):
    if (round(abs(num), 2) <= 3.141): return num
    elif (num > 0): return minusPiToPi(num - 3.14)
    elif (num < 0): return minusPiToPi(num + 3.14)

class SquareDrive(Node):

    def __init__(self):
        super().__init__('square_test')

        #self.drive_time_period = 0.05
        #self.drive_timer = self.create_timer(self.drive_time_period, self.square_drive)

        self.each_side = self.create_timer(4, self.each_side)

        self.odom_time_period_1 = 1
        self.odom_timer = self.create_timer(self.odom_time_period_1, self.odom_1)

        self.odom_time_period_2 = 0.05
        self.odom_timer = self.create_timer(self.odom_time_period_1, self.odom_2)

        self.odom_time_period_3 = 0.05
        self.odom_timer = self.create_timer(self.odom_time_period_1, self.odom_3)

        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

        self.linear_x = 0.5
        self.linear_y = 0.0
        self.angular_z = 0.0

    def each_side(self):
        self.drive_forward()
        self.rotate_anticlock()
        print('side complete')

    def drive_forward(self):
        self.linear_x = 0.5

    def rotate_anticlock(self):
        self.heading += 1.57
        self.heading = minusPiToPi(self.heading)
        #print(self.heading)

    def odom_1(self):
        self.x += (self.linear_x * math.cos(self.heading))* self.odom_time_period_1
        self.y += (self.linear_x * math.sin(self.heading)) * self.odom_time_period_1
        self.heading += self.angular_z * self.odom_time_period_1
        print(f'method1: position: ({ round(self.x, 6) }, { round(self.y, 6) }), direction: { round(self.heading, 6) }')

    def odom_2(self):
        self.x += (self.linear_x * math.cos(self.heading))* self.odom_time_period_2
        self.y += (self.linear_x * math.sin(self.heading)) * self.odom_time_period_2
        self.heading += self.angular_z * self.odom_time_period_2
        print(f'method2: position: ({ round(self.x, 6) }, { round(self.y, 6) }), direction: { round(self.heading, 6) }')

    def odom_3(self):
        #arc update
        
        self.x += (self.linear_x * math.cos(self.heading) - self.angular_z * self.y)* self.odom_time_period_3
        self.y += (self.linear_x * math.sin(self.heading) + self.angular_z * self.x) * self.odom_time_period_3
        self.heading += self.angular_z * self.odom_time_period_3
        print(f'method3: position: ({ round(self.x, 6) }, { round(self.y, 6) }), direction: { round(self.heading, 6) }')

    

def main():
    rclpy.init()
    square_test = SquareDrive()
    start = time.time()
    while rclpy.ok() and (time.time() - start < 16.0):
        rclpy.spin_once(square_test, timeout_sec=0.1)
    
    square_test.destroy_node()
    rclpy.try_shutdown()



