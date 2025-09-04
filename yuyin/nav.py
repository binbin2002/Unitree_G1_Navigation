#!/usr/bin/env python3
# -*- coding: utf-8 -*-

'''
@brief
    功能：给定多个目标点，依次移动机器人到每个点，然后播放对应的音频
    1.订阅 /move_base/feedback 获取当前位姿
    2.发布导航目标（MoveBaseActionGoal）
    3.当距离目标点小于阈值时，检查姿态，若姿态不符合目标姿态，则通过速度控制调整姿态
'''

import rospy
import math
import os
import threading
import tf.transformations as tft
from move_base_msgs.msg import MoveBaseActionGoal, MoveBaseActionFeedback
from geometry_msgs.msg import Twist
from actionlib_msgs.msg import GoalID
from playsound import playsound


class MultiNavPointPlayer:
    def __init__(self, points, threshold=0.2, angle_threshold=0.1):
        self.points = points  # 目标点列表
        self.threshold = threshold  # 到达目标的距离阈值
        self.angle_threshold = angle_threshold  # 姿态角度阈值（弧度）
        self.reached = False

        # 发布导航目标（MoveBaseActionGoal）
        self.goal_pub = rospy.Publisher("/move_base/goal", MoveBaseActionGoal, queue_size=1)
        # 发布速度控制命令
        self.cmd_vel_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=1)
        # 订阅 /move_base/feedback 获取当前位姿
        self.feedback_sub = rospy.Subscriber("/move_base/feedback", MoveBaseActionFeedback, self.feedback_callback)
        # 添加 move_base/cancel 服务客户端
        self.cancel_pub = rospy.Publisher("/move_base/cancel", GoalID, queue_size=1)

        rospy.sleep(1.0)  # 等待 topic 连接

    def publish_goal(self, target_x, target_y, target_theta):
        goal = MoveBaseActionGoal()
        goal.goal.target_pose.header.frame_id = "map"
        goal.goal.target_pose.header.stamp = rospy.Time.now()
        goal.goal.target_pose.pose.position.x = target_x
        goal.goal.target_pose.pose.position.y = target_y
        q = tft.quaternion_from_euler(0, 0, target_theta)
        goal.goal.target_pose.pose.orientation.x = q[0]
        goal.goal.target_pose.pose.orientation.y = q[1]
        goal.goal.target_pose.pose.orientation.z = q[2]
        goal.goal.target_pose.pose.orientation.w = q[3]

        rospy.loginfo(f"[导航目标] x={target_x}, y={target_y}, θ={target_theta}")
        self.goal_pub.publish(goal)

    def adjust_orientation(self, angle_diff):
        """通过速度控制调整姿态"""
        twist = Twist()
        angular_speed = 0.2  # 角速度（弧度/秒）

        rospy.loginfo("[姿态调整] 开始调整姿态...")
        rate = rospy.Rate(1)  # 1Hz，确保每次调整运行 1 秒以上

        while abs(angle_diff) > self.angle_threshold and not rospy.is_shutdown():
            # 根据角度差设置角速度方向
            twist.angular.z = angular_speed if angle_diff > 0 else -angular_speed
            self.cmd_vel_pub.publish(twist)

            # 输出当前角度差
            rospy.loginfo(f"[姿态调整] 当前姿态角度差: {angle_diff:.4f} rad")

            # 等待 1 秒，确保调整命令生效
            rospy.sleep(1.0)

            # 实时更新角度差
            current_orientation = self.get_current_orientation()
            angle_diff = self.target_theta - current_orientation
            angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))  # 归一化到 [-π, π]

        # 停止机器人
        twist.angular.z = 0
        self.cmd_vel_pub.publish(twist)
        rospy.loginfo("[姿态调整] 姿态调整完成。")

    def feedback_callback(self, msg):
        if self.reached:
            return

        current_pose = msg.feedback.base_position.pose
        dx = current_pose.position.x - self.target_x
        dy = current_pose.position.y - self.target_y
        dist = math.hypot(dx, dy)  # 欧氏距离

        # 获取当前姿态角度
        current_orientation = current_pose.orientation
        _, _, current_theta = tft.euler_from_quaternion([
            current_orientation.x,
            current_orientation.y,
            current_orientation.z,
            current_orientation.w
        ])

        # 计算目标姿态与当前姿态的角度差
        angle_diff = self.target_theta - current_theta
        angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))  # 归一化到 [-π, π]

        rospy.loginfo_throttle(2, f"[当前位置] ({current_pose.position.x:.2f}, {current_pose.position.y:.2f}) -> 距离目标 {dist:.2f} m, 姿态角度差 {angle_diff:.2f} rad")

        if dist <= self.threshold:
            if abs(angle_diff) <= self.angle_threshold:
                rospy.loginfo("[到达目标] 终止 move_base 并播放音频...")
                self.reached = True

                # 发布空的 GoalID 以取消当前目标
                cancel_msg = GoalID()
                self.cancel_pub.publish(cancel_msg)

                self.play_audio()
            else:
                rospy.loginfo("[姿态调整] 姿态不符合目标，开始调整姿态...")
                self.adjust_orientation(angle_diff)

    def play_audio(self):
        def _play():
            rospy.sleep(5)  # 到达目标点后等待 4 秒
            abs_path = os.path.abspath(self.audio_file)
            try:
                playsound(abs_path)  # 阻塞直到播放完成
                rospy.loginfo("[完成] 音频播放结束。")
            except Exception as e:
                rospy.logerr(f"[错误] 音频播放失败: {e}")

        t = threading.Thread(target=_play)
        t.start()

    def run(self):
        for i, point in enumerate(self.points):
            rospy.loginfo(f"开始导航到目标点 {i + 1}: x={point['x']}, y={point['y']}, θ={point['theta']}")
            self.target_x = point["x"]
            self.target_y = point["y"]
            self.target_theta = point["theta"]
            self.audio_file = point["audio"]
            self.reached = False

            self.publish_goal(self.target_x, self.target_y, self.target_theta)

            # 等待导航完成
            while not self.reached and not rospy.is_shutdown():
                rospy.sleep(0.5)

        rospy.loginfo("所有目标点导航完成！")


if __name__ == "__main__":
    rospy.init_node("multi_nav_point_player")

    # 定义多个目标点，每个点包含 x, y, theta 和对应的音频文件路径
    points = [
        {"x": -3.106, "y": 1.349, "theta": 0.001, "audio": "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/1.mp3"},
        # {"x": 2.0, "y": 3.0, "theta": 1.57, "audio": "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/2.mp3"},
        # {"x": -1.0, "y": -2.0, "theta": 3.14, "audio": "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/3.mp3"},
        # {"x": 4.0, "y": 1.0, "theta": -1.57, "audio": "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/4.mp3"},
        # {"x": -2.0, "y": 5.0, "theta": 0.0, "audio": "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/5.mp3"},
    ]

    # 创建导航器并运行
    navigator = MultiNavPointPlayer(points, threshold=0.3, angle_threshold=0.1)
    navigator.run()