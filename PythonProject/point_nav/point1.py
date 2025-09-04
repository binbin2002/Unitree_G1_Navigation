#!/usr/bin/env python3
# -*- coding: utf-8 -*-

'''
@brief
    功能：给定单个目标点，移动机器人到该点，然后播放音频
    1.订阅 /move_base/feedback 获取当前位姿
    2.发布导航目标（MoveBaseActionGoal）
    3.当距离目标点小于阈值时，终止 move_base 并播放音频'''
import rospy
import math
import os
import threading
import tf.transformations as tft
from move_base_msgs.msg import MoveBaseActionGoal, MoveBaseActionFeedback
from std_msgs.msg import Header
from playsound import playsound
from actionlib_msgs.msg import GoalID

#s 
#

class NavPointPlayer:
    def __init__(self, target_x, target_y, target_theta, audio_file, threshold=0.2):

        self.target_x = target_x
        self.target_y = target_y
        self.target_theta = target_theta
        self.audio_file = audio_file
        self.threshold = threshold # 到达目标的距离阈值
        self.reached = False

        # 发布导航目标（MoveBaseActionGoal）
        self.goal_pub = rospy.Publisher("/move_base/goal", MoveBaseActionGoal, queue_size=1)
        # 订阅 /move_base/feedback 获取当前位姿
        self.feedback_sub = rospy.Subscriber("/move_base/feedback", MoveBaseActionFeedback, self.feedback_callback)
        # 添加 move_base/cancel 服务客户端
        self.cancel_pub = rospy.Publisher("/move_base/cancel", GoalID, queue_size=1)
          # 注册节点关闭时的回调函数
        rospy.on_shutdown(self.on_shutdown)
        
        rospy.sleep(1.0)  # 等待topic连接
        self.publish_goal()

    def publish_goal(self):
        goal = MoveBaseActionGoal()
        goal.goal.target_pose.header.frame_id = "map"
        goal.goal.target_pose.header.stamp = rospy.Time.now()
        goal.goal.target_pose.pose.position.x = self.target_x
        goal.goal.target_pose.pose.position.y = self.target_y
        q = tft.quaternion_from_euler(0, 0, self.target_theta)
        goal.goal.target_pose.pose.orientation.x = q[0]
        goal.goal.target_pose.pose.orientation.y = q[1]
        goal.goal.target_pose.pose.orientation.z = q[2]
        goal.goal.target_pose.pose.orientation.w = q[3]

        rospy.loginfo(f"[导航目标] x={self.target_x}, y={self.target_y}, θ={self.target_theta}")
        self.goal_pub.publish(goal)

    def feedback_callback(self, msg):
        if self.reached:
            return

        current_pose = msg.feedback.base_position.pose
        dx = current_pose.position.x - self.target_x
        dy = current_pose.position.y - self.target_y
        dist = math.hypot(dx, dy)  # 欧氏距离

        rospy.loginfo_throttle(2, f"[当前位置] ({current_pose.position.x:.2f}, {current_pose.position.y:.2f}) -> 距离目标 {dist:.2f} m")

        if dist <= self.threshold:
            rospy.loginfo("[到达目标] 终止 move_base 并播放音频...")
            self.reached = True

            # 发布空的 GoalID 以取消当前目标
            cancel_msg = GoalID()
            self.cancel_pub.publish(cancel_msg)

            self.play_audio()

    def play_audio(self):
        def _play():
            rospy.sleep(4)  # 到达目标点后等待 4 秒
            abs_path = os.path.abspath(self.audio_file)
            try:
                playsound(abs_path)  # 阻塞直到播放完成
                rospy.loginfo("[完成] 音频播放结束，退出程序。")
                rospy.signal_shutdown("任务完成")
            except Exception as e:
                rospy.logerr(f"[错误] 音频播放失败: {e}")

        t = threading.Thread(target=_play)
        t.start()
    
    def on_shutdown(self):
        """
        节点关闭时的回调函数，停止 move_base
        """
        rospy.loginfo("[关闭节点] 停止 move_base...")
        cancel_msg = GoalID()
        self.cancel_pub.publish(cancel_msg)

if __name__ == "__main__":
    rospy.init_node("nav_point_player")

    # ===== 修改这里即可 =====
#    target_x = 1.50857
#    target_y = 0.30229
#    target_theta = 0
    target_x=-3.1062450408935547
    target_y=1.3492813110351562
    target_theta=0.00099945068359375
#    target_theta = -3.037
    
    audio_file = "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/1.mp3"

    threshold = 0.3  # 从 0.5 米减小到 0.2 米

    node = NavPointPlayer(target_x, target_y, target_theta, audio_file, threshold)
    rospy.spin()
