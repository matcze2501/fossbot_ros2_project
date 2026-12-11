import time
import cv2
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge

class ClickControl(Node):
    def __init__(self):
        super().__init__('click_control')
         self.speed = self.declare_parameter('speed', 0.2).value
         self.duration = self.declare_parameter('move_time', 2.0).value
         self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
         self.bridge = CvBridge()
         self.v = self.end = self.last = 0.0
         self.create_subscription(Image, '/camera/image_raw',
         self.camera, qos_profile_sensor_data)

         cv2.namedWindow('Sterowanie')
         cv2.setMouseCallback('Sterowanie', self.mouse)
         self.create_timer(0.1, self.update)

    def camera(self, msg):
         frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
         frame = cv2.resize(frame, (640, 480))
         self.last = time.monotonic()
         cv2.line(frame, (0, 240), (640, 240), (0, 255, 255), 2)
         cv2.imshow('Sterowanie', frame)

    def mouse(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.v = self.speed if y < 240 else -self.speed
            self.end = time.monotonic() + self.duration
        elif event == cv2.EVENT_RBUTTONDOWN:
            self.v = 0.0

    def update(self):
        now = time.monotonic()
        if now >= self.end or now - self.last > 2:
            self.v = 0.0
        msg = Twist()
        msg.linear.x = self.v
        self.pub.publish(msg)
        cv2.waitKey(1)
def main():
    rclpy.init()
    node = ClickControl()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
finally:
    if rclpy.ok():
        node.pub.publish(Twist())
        rclpy.shutdown()
    cv2.destroyAllWindows()
    node.destroy_node()
