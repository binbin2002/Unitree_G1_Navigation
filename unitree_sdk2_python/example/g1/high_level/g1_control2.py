#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
import sys

from unitree_sdk2py.core.channel import ChannelFactoryInitialize
from unitree_sdk2py.g1.loco.g1_loco_client import LocoClient


class CmdVelController:
    def __init__(self, network_interface):
        # 初始化 Unitree SDK
        rospy.loginfo("Initializing Unitree LocoClient...")
        ChannelFactoryInitialize(0, network_interface)

        self.sport_client = LocoClient()
        self.sport_client.SetTimeout(10.0)
        self.sport_client.Init()

        # 阈值参数（可调）
        self.stop_threshold = 0.1      # vx, vy, wz 都小于该值 → 停止
        self.linear_threshold = 0.1     # x, y 速度小于该值时认为几乎不动
        self.angular_threshold = 0.3    # 角速度大于该值时可以旋转

        # 订阅 /cmd_vel
        rospy.Subscriber("/cmd_vel", Twist, self.cmd_vel_callback)
        rospy.loginfo("Subscribed to /cmd_vel")

    def cmd_vel_callback(self, msg: Twist):
        vx = msg.linear.x      # 前后移动
        vy = msg.linear.y      # 横向移动
        wz = msg.angular.z     # 旋转

        # ========== 1. 当速度、角速度都太小的时候，停止 ==========
        if abs(vx) < self.stop_threshold and abs(vy) < self.stop_threshold and abs(wz) < self.stop_threshold:
            rospy.logwarn("Velocity and angular velocity too small. Robot stop.")
            self._send_move(0.0, 0.0, 0.0)
            return

        # ========== 2. 当 x,y 速度小于 linear_threshold 且角速度大于 angular_threshold ==========
        if abs(vx) < self.linear_threshold and abs(vy) < self.linear_threshold and abs(wz) >= self.angular_threshold:
            rospy.loginfo("Small linear velocity, rotating in place.")
            self._send_move(0.0, 0.0, wz)
            return

        # ========== 3. 其它情况，正常发送 ==========
        rospy.loginfo(f"Send Move: vx={vx:.2f}, vy={vy:.2f}, wz={wz:.2f}")
        self._send_move(vx, vy, wz)

    def _send_move(self, vx, vy, wz):
        try:
            self.sport_client.Move(vx, vy, wz)
        except Exception as e:
            rospy.logerr(f"Failed to send Move command: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: rosrun your_package cmd_vel_control.py networkInterface")
        sys.exit(-1)

    network_interface = sys.argv[1]

    rospy.init_node("unitree_cmd_vel_controller", anonymous=False)
    rospy.logwarn("Make sure the robot is in a safe environment before sending cmd_vel commands!")

    controller = CmdVelController(network_interface)

    rospy.spin()
