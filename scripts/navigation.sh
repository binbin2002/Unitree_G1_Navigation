#!/bin/bash

# 切换到工作目录
cd ~/Desktop/HongTu/G1Nav2D/

# 加载 ROS 环境
source devel/setup.bash

# 启动 ROS launch 文件
roslaunch fastlio navigation.launch
