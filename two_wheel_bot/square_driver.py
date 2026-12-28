import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class SquareDriver(Node):
    def __init__(self):
        super().__init__('square_driver')

        # Publish speed commands on /cmd_vel (queue size 10)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)

        # Speeds and timing (your Exercise 8 math)
        self.speed = 0.2                  # m/s forward
        self.turn_speed = 0.5             # rad/s turning left
        self.side_time = 1.3 / self.speed                 # 1 m side = 5.0 s
        self.turn_time = 4.141  # 90 deg = ~3.14 s

        # State: start by driving forward on side 1
        self.state = 'forward'
        self.sides_done = 0
        self.state_start = self.now()

        # Run tick() 10 times a second
        self.timer = self.create_timer(0.1, self.tick)
        self.get_logger().info('Driving a 1 m square...')

    def now(self):
        # Current time in seconds (follows Gazebo's clock when use_sim_time is on)
        return self.get_clock().now().nanoseconds / 1e9

    def tick(self):
        elapsed = self.now() - self.state_start
        cmd = Twist()

        if self.state == 'forward':
            if elapsed < self.side_time:
                cmd.linear.x = self.speed
            else:
                self.switch('turn')

        elif self.state == 'turn':
            if elapsed < self.turn_time:
                cmd.angular.z = self.turn_speed
            else:
                self.sides_done += 1
                self.get_logger().info(f'Side {self.sides_done} of 4 done')
                self.switch('done' if self.sides_done == 4 else 'forward')

        # In 'done', cmd stays all zeros, so the robot stays stopped
        self.pub.publish(cmd)

    def switch(self, new_state):
        self.state = new_state
        self.state_start = self.now()
        if new_state == 'done':
            self.get_logger().info('Square complete. Stopping.')


def main():
    rclpy.init()
    node = SquareDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub.publish(Twist())  # send one stop command before exiting
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
