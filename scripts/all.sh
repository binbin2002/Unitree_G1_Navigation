#!/bin/bash

# 定义脚本的绝对路径
scripts=(
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/begin.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point1.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point2.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point3.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point4.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point5.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point6.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point7.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/point8.py"
    "/home/fk/Desktop/HongTu/PythonProject/point_nav/home.py"
)

# 依次运行脚本
for script in "${scripts[@]}"; do
    echo "运行脚本: $script"
    python3 $script
    echo "完成: $script"
    echo "等待 5 秒后运行下一个脚本..."
    sleep 5  # 等待 5 秒
done

echo "所有脚本运行完成！"
