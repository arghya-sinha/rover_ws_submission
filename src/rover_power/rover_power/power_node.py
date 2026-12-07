import random
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

from mars_msgs.msg import RoverOdometry

class PowerNode(Node):
    def __init__(self):
        super().__init__('power_node')
        self.pub = self.create_publisher(Float32MultiArray, 'rover/power' , 10)

        self.battery = 100.0
        self.temperature = 20.0
        self.drain = 0.0

        #initial publish
        msg = Float32MultiArray()
        msg.data = [self.battery, self.temperature, self.drain]
        self.pub.publish(msg)
        
        from rcl_interfaces.msg import ParameterDescriptor
        publish_hz_descriptor = ParameterDescriptor(description='parameter that sets publishing frequency of this (power) node')
        self.declare_parameter('publish_hz', 1.0, publish_hz_descriptor)
        param_publish_hz = self.get_parameter('publish_hz').get_parameter_value().double_value
        self.get_logger().info(f'publish_hz parameter = {param_publish_hz}')

        self.timer = self.create_timer(param_publish_hz, self.tick)
        

        self.linear_x = 0.0
        self.angular_z = 0.0

        self.sub = self.create_subscription(
            RoverOdometry,
            'cmd_vel',
            self.receive_data,
            10
        )

        self.timer_drain = self.create_timer(1, self.drain_battery)

    def tick(self):
        # TODO: reduce battery by a small random amount, never below 0
        #if (self.battery > 2):
        #    self.battery += -2
        #else: 
        #    return

        # TODO: change temperature by a random step of at most 0.5,
        # and keep it between -20 and 80
        if (abs(self.temperature - 30) < 49.5):
            self.temperature += random.uniform(0.0, 0.5)
        else:
            return
        
        msg = Float32MultiArray()
        msg.data = [self.battery, self.temperature, self.drain]
        self.pub.publish(msg)
        self.get_logger().info(f'battery={self.battery:.1f}% temp={self.temperature:.1f}C drain_rate={self.drain*100:.3f}% per s')

    def receive_data(self, data):
        self.linear_x = data.velocity.linear.x
        self.angular_z = data.velocity.angular.z #these values will change once every ~3~ 1 seconds since that is how it has been set in ~drive_node.py~ in power_node i.e publish_hz

    def drain_battery(self):

        self.drain = 0.0 #reset at beginning of this iteration

        if (self.linear_x == 0): 
            self.drain += 0.0005
        else:
            self.drain += ( 0.011*abs(self.linear_x) + 0.0005 )

        if not (abs(self.temperature - 30.0) <= 30.0): self.drain *= 1.5

        self.battery *= (1-self.drain)

        print(f'Drain battery by { (self.drain) * (self.battery) }')

        #self.drain = 0.0 #reset for next iteration

def main():
    rclpy.init()
    power_node = PowerNode()
    try:
        rclpy.spin(power_node)
    except KeyboardInterrupt:
        pass
    finally:
        power_node.destroy_node()
        rclpy.try_shutdown()
