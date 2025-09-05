#!/usr/bin/env python3
# -*- coding: utf-8 -*-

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
        """
        初始化导航器
        :param points: 目标点列表，每个点包含 x, y, theta 和音频文件路径。
        :param threshold: 到达目标点的距离阈值。
        :param angle_threshold: 姿态角度阈值（弧度）。
        """
        self.points = points
        self.threshold = threshold
        self.angle_threshold = angle_threshold
        self.reached = False
        self.current_pose = None  # 初始化当前位姿
        
        # ROS 话题和服务
        self.goal_pub = rospy.Publisher("/move_base/goal", MoveBaseActionGoal, queue_size=1)
        self.cmd_vel_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=1)
        self.feedback_sub = rospy.Subscriber("/move_base/feedback", MoveBaseActionFeedback, self.feedback_callback)
        self.cancel_pub = rospy.Publisher("/move_base/cancel", GoalID, queue_size=1)

        rospy.sleep(1.0)  # 等待话题连接
        rospy.on_shutdown(self.on_shutdown)  # 注册节点关闭时的回调函数

    def normalize_angle(self, angle):
        """将角度归一化到 [-π, π]"""
        return math.atan2(math.sin(angle), math.cos(angle))

    def publish_goal(self, target_x, target_y, target_theta):
        """发布导航目标"""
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

        rospy.loginfo(f"[导航目标] x={target_x}, y={target_y}, θ={target_theta:.3f}")
        self.goal_pub.publish(goal)

    def feedback_callback(self, msg):
        """处理导航反馈，判断是否到达目标点"""
        if self.reached:
            return

        current_pose = msg.feedback.base_position.pose
        dx = current_pose.position.x - self.target_x
        dy = current_pose.position.y - self.target_y
        dist = math.hypot(dx, dy)

        # 当前 yaw
        _, _, current_theta = tft.euler_from_quaternion([
            current_pose.orientation.x,
            current_pose.orientation.y,
            current_pose.orientation.z,
            current_pose.orientation.w
        ])

        # 角度差
        angle_diff = self.normalize_angle(self.target_theta - current_theta)

        rospy.loginfo_throttle(
            2, f"[当前位置] ({current_pose.position.x:.2f}, {current_pose.position.y:.2f}) "
            f"-> 距离目标 {dist:.2f} m, 姿态差 {angle_diff:.2f} rad"
        )

        # 到达位置阈值
        if dist <= self.threshold:
            # 姿态不对齐，先调整姿态
            if abs(angle_diff) > self.angle_threshold:
                rospy.loginfo("[姿态调整] 姿态未对齐，开始微调...")
                current_theta = self.adjust_orientation(current_theta)

                # 更新角度差
                angle_diff = self.normalize_angle(self.target_theta - current_theta)

            # 姿态对齐后停止机器人并播放音频
            if abs(angle_diff) <= self.angle_threshold:
                rospy.loginfo("[到达目标] 姿态调整完成，停止 move_base 并播放音频...")
                self.reached = True

                # 取消当前目标
                self.cancel_pub.publish(GoalID())

                # 播放音频
                self.play_audio()

    def adjust_orientation(self,current_theta):
        """使用 feedback 调整姿态，直到对齐"""
        twist = Twist()
        angular_speed = 0.5  # rad/s
        rate = rospy.Rate(2)  # 2Hz

        while not rospy.is_shutdown():
            try:
                msg = rospy.wait_for_message("/move_base/feedback", MoveBaseActionFeedback, timeout=1.0)
            except rospy.ROSException:
                rospy.logwarn("[姿态调整] 等待 feedback 超时")
                continue

            current_pose = msg.feedback.base_position.pose
            _, _, current_theta = tft.euler_from_quaternion([
                current_pose.orientation.x,
                current_pose.orientation.y,
                current_pose.orientation.z,
                current_pose.orientation.w
            ])
            angle_diff = self.normalize_angle(self.target_theta - current_theta)

            if abs(angle_diff) <= self.angle_threshold:
                break

            twist.angular.z = angular_speed if angle_diff > 0 else -angular_speed
            self.cmd_vel_pub.publish(twist)

            direction = "逆时针" if twist.angular.z > 0 else "顺时针"
            rospy.loginfo(f"[姿态调整] 当前角度差: {angle_diff:.3f} rad, 调整方向: {direction}")

            rate.sleep()

        # 停止旋转
        twist.angular.z = 0
        self.cmd_vel_pub.publish(twist)
        rospy.loginfo("[姿态调整] 调整完成")

        return current_theta

    def play_audio(self):
        """播放音频"""
        def _play():
            rospy.sleep(2)  # 到达后等待稳定
            abs_path = os.path.abspath(self.audio_file)
            try:
                playsound(abs_path)
                rospy.loginfo("[完成] 音频播放结束。")
            except Exception as e:
                rospy.logerr(f"[错误] 音频播放失败: {e}")

        threading.Thread(target=_play).start()

    def on_shutdown(self):
        """节点关闭时的回调函数，停止 move_base"""
        rospy.loginfo("[关闭节点] 停止 move_base...")
        cancel_msg = GoalID()
        self.cancel_pub.publish(cancel_msg)

    def run(self):
        """依次导航到多个点"""
        for i, point in enumerate(self.points):
            rospy.loginfo(f"开始导航到目标点 {i + 1}: x={point['x']}, y={point['y']}, θ={point['theta']}")
            self.target_x = point["x"]
            self.target_y = point["y"]
            self.target_theta = point["theta"]
            self.audio_file = point["audio"]
            self.reached = False

            self.publish_goal(self.target_x, self.target_y, self.target_theta)

            while not self.reached and not rospy.is_shutdown():
                rospy.sleep(0.5)

        rospy.loginfo("所有目标点已完成导航。")


if __name__ == "__main__":
    rospy.init_node("multi_nav_point_player")

    points = [
        {"x": -3.106, "y": 1.349, "theta": 0.0,
         "audio": "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/1.mp3"},
        # 你可以继续添加点
    ]

    navigator = MultiNavPointPlayer(points, threshold=0.3, angle_threshold=0.5)
    navigator.run()