from mars_msgs.action import DriveTo

import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from mars_msgs.srv import SetMode

class MissionClient(Node):

    def __init__(self):
        super().__init__('mission_client')
        self._mission_client = ActionClient(self, DriveTo, '/r1/rover/drive_to')

        self.cli = self.create_client(SetMode, '/r1/rover/set_mode')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.request = SetMode.Request()

    def send_request(self, mode):
        self.request.mode = mode
        return self.cli.call_async(self.request)

    def send_goal(self):
        goal_msg = DriveTo.Goal()
        goal_msg.x = 12.0
        goal_msg.y = 13.0
        goal_msg.tolerance = 0.3

        self._mission_client.wait_for_server()

        self._send_goal_future = self._mission_client.send_goal_async(
                    goal_msg,
                    feedback_callback=self.feedback_callback)

        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        self.get_logger().info('Goal accepted')

        self._get_result_future = goal_handle.get_result_async()

        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f"Result: Rover has {'' if result.reached == True else 'not'} reached shelter; final error = {result.final_error} | battery used = {result.battery_used}")
        rclpy.shutdown()

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Received feedback: dist from shelter = {feedback.distance_remaining} | battery = {feedback.battery_pct}')

def main(args=None):
    rclpy.init(args=args)

    mission_client = MissionClient()
    future = mission_client.send_request(sys.argv[1])
    rclpy.spin_until_future_complete(mission_client, future)

    response = future.result()
    mission_client.get_logger().info(f"Mode switched to: {sys.argv[1]} | {'SUCCESSFUL' if response.accepted == True else 'UNSUCCESSFUL'} | reason: {response.reason}")

    mission_client.send_goal()

    try:
        rclpy.spin(mission_client)
    except KeyboardInterrupt:
        pass
    finally: 
        mission_client.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()



if __name__ == '__main__':
    main()

