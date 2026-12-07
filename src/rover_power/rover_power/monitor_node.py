import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32MultiArray, String

class MonitorSubscriber(Node):

    def __init__(self):
        super().__init__('monitor_node')

        self.show = self.create_timer(1, self.show_data)
        self.health_sub_ = self.create_subscription(
            String,
            'rover/health',
            self.listener_callback_health,
            10
        )
        self.power_sub_ = self.create_subscription(
            Float32MultiArray,
            'rover/power',
            self.listener_callback_power,
            10
        )
        #self.monitor_publisher = self.create_publisher(String, '/rover/monitor', 10)

        self.stale_power = 3
        self.stale_health = 3

        self.health = '--empty--' #initialising
        self.battery = -1.0
        self.temperature = -1.0

    def listener_callback_health(self, health_msg):
        #self.get_logger().info('callback fired')
        self.health = health_msg.data
        self.stale_health = 0
        #battery, temperature = power_msg.data[0], power_msg.data[1]
        #self.monitor_publisher.publish(health)
        #self.get_logger().info(self.health.data)
        #self.get_logger().info(f"[ROVER] battery {battery} | temperature {temperature} | health {health}")

    def listener_callback_power(self, power_msg):
        self.battery, self.temperature = power_msg.data[0], power_msg.data[1]
        self.stale_power = 0
        #self.get_logger().info(f'battery: {self.battery:.2f}% | temp {self.temperature:.2f} C | health {self.health}')
        #print(f'battery: {self.battery:.2f}% | temp {self.temperature:.2f} C | health {self.health}')
        #print(f'battery: {self.battery}% | temp {self.temperature} C | health {self.health}')

    def show_data(self):
        print(f"{"STALE" if self.stale_power >= 3 else ""} battery: {self.battery:.2f}% | {"STALE" if self.stale_power >= 3 else ""} temp: {self.temperature:.2f} C | {"STALE" if self.stale_health >= 3 else ""} health: {self.health}")
        self.stale_health += 1
        self.stale_power += 1


def main(args=None):
    rclpy.init(args=args)
    monitor_node = MonitorSubscriber()
    try:
        rclpy.spin(monitor_node)
    except KeyboardInterrupt:
        pass
    finally:
        monitor_node.destroy_node()
        rclpy.try_shutdown()
