#!/bin/bash

while true; do
    # 提示用户选择要运行的脚本
    echo "请选择要运行的脚本:"
    echo "1) point1"
    echo "2) point2"
    echo "3) point3"
    echo "4) point4"
    echo "5) point5"
    echo "6) point6"
    echo "7) point7"
    echo "8) point8"
    echo "0) 退出"
    read -p "输入数字 (0-8): " choice

    # 根据用户选择运行对应的脚本
    case $choice in
        1)
            echo "运行 point1.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point1.py
            ;;
        2)
            echo "运行 point2.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point2.py
            ;;
        3)
            echo "运行 point3.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point3.py
            ;;
        4)
            echo "运行 point4.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point4.py
            ;;
        5)
            echo "运行 point5.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point5.py
            ;;
        6)
            echo "运行 point6.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point6.py
            ;;
        7)
            echo "运行 point7.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point7.py
            ;;
        8)
            echo "运行 point8.py..."
            python3 ~/Desktop/HongTu/PythonProject/point_nav/point8.py
            ;;
        0)
            echo "退出程序。"
            break
            ;;
        *)
            echo "无效的选择，请输入 0-8 之间的数字。"
            ;;
    esac
done
