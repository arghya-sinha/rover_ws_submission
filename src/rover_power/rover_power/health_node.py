import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32MultiArray, String

class HealthSubscriber(Node):

    def __init__(self):
        super().__init__('Health_Subscriber')
        self.sub = self.create_subscription(
            Float32MultiArray,
            'rover/power',
            self.on_power,
            10
        )
        self.initiate = 0
        self.pub = self.create_publisher(String, 'rover/health', 10)
        self.health = 'HEALTHY'
        self.healthy_threshold = 40.0

        pub_qos = self.pub.qos_profile
        pub_qos.durability = 2
        #print(self.pub.qos_profile)
        #print(pub_qos.durability)

    def on_power(self, msg):
        battery, temperature = msg.data[0], msg.data[1]
        health_msg = String()

        if (temperature > 70.0):
            health_msg.data = "OVERHEAT"
        elif (battery > self.healthy_threshold):
            health_msg.data = "HEALTHY"
        elif (battery > 15.0):
            health_msg.data = "WARNING"
            self.healthy_threshold = 43.0 #once in WARNING, only go back to HEALTHY if battery > 43%
        else: health_msg.data = "CRITICAL"
        
        #self.pub.publish(health_msg) don't publish all the time, only when health changes

        if (self.initiate == 0):
            self.pub.publish(health_msg)
            self.initiate = 1 #this ensures that this condition fires only once at the beginning, hence this node publishes an initial health, then publishes only when health changes

        if (health_msg.data != self.health):
            self.get_logger().info('Health has changed to: "%s"' % health_msg.data)
        #    self.pub.publish(health_msg)

        self.pub.publish(health_msg)

        self.health = health_msg.data

def main():
    rclpy.init()
    health_node = HealthSubscriber()
    try:
        rclpy.spin(health_node)
    except KeyboardInterrupt:
        pass
    finally:
        health_node.destroy_node()
        rclpy.try_shutdown()
