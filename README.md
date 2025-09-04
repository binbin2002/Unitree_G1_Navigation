<div align="center">
  <h1 align="center"> 「元启・鸿图HongTu」 </h1>
  <h3 align="center"> 上海元启智体 </h3>
</div>

## 部署

### 克隆仓库
  ``` bash
  git clone https://github.com/yuanqizhiti/HongTu.git
  ```

### 2D导航
- 安装 [Livox SDK2](https://github.com/Livox-SDK/Livox-SDK2)
    ```bash
    sudo apt install cmake
    ```

    ```bash
    git clone https://github.com/Livox-SDK/Livox-SDK2.git
    cd ./Livox-SDK2/
    mkdir build
    cd build
    cmake .. && make -j
    sudo make install
    ```

- 更改雷达ip及地图保存路径
  ``` bash
  # 修改本机与雷达ip
  cd HongTu/G1Nav2D/HongTu/src/livox_ros_driver2-master/config/
  gedit MID360_config.json
  
  # 修改地图保存路径，将该文件下最底部路径改为自己的电脑
  cd HongTu/G1Nav2D/src/fastlio2/src/
  gedit map_builder_node.cpp
  ```

- 编译程序
  ``` bash
  cd HongTu/G1Nav2D/
  catkin_make
  
  #遇到报错可先执行以下命令
  cd HongTu/G1Nav2D/livox_ros_driver2-master/
  ./build.sh ROS1
  cd HongTu/G1Nav2D/
  catkin_make
  ```

- 安装依赖包
  ``` bash
  sudo apt install ros-noetic-local-planner ros-noetic-global-planner ros-noetic-costmap-server
  ```

- 建图及保存
  ``` bash
  # 建图
  cd HongTu/G1Nav2D/
  source devel/setup.bash
  roslaunch fastlio mapping.launch
  
  # 打开新终端
  cd HongTu/G1Nav2D/
  source devel/setup.bash
  # 保存地图，自定义路径及地图名称
  rosrun map_server map_saver map:=/projected_map -f /home/nvidia/mymap
  ```

- 编辑地图
  ``` bash
  # 打开地图，利用Map Eraser Tool修改地图，ctrl+加号或减号可修改画笔大小，保存地图
  source devel/setup.bash
  roslaunch ros_map_edit map_edit.lunch
  ```

- 开启导航
  ``` bash
  #修改地图路径
  cd HongTu/G1Nav2D/fastlio2/config/
  gedit gridmap_load.launch
  
  # 启动导航，启动导航后需自行按照雷达位置重定位
  cd HongTu/G1Nav2D/
  source devel/setup.bash
  roslaunch fastlio navigation.launch
  ```

- 启动运控  
安装unitree_sdk2_python参考[宇树官方文档](https://github.com/unitreerobotics/unitree_sdk2_python.git)
  ``` bash
  # 打开新终端，网口可通过ifconfig命令查询自行更改
  cd HongTu/unitee_sdk2_python/example/g1/high_level/
  python3 g1_control.py 网口
  ```
在rviz中发布目标点即可自主导航

### 语音交互

## 实机测试 09.03
### 1. 开始建图
``` bash
# 开始建图
source devel/setup.bash
roslaunch fastlio mapping.launch
```
1. 3d建图————运行重构的fastlio2，保存pcd点云文件
2. 2d建图————修改octomap_server.launch的max_Z min_Z，得到2d栅格地图
```bash
#保存地图
rosrun map_server map_saver map:/projected_map -f /home/nvidia/map
```
### 2. 地图编辑
1. 3d地图编辑————通过cloudcompare直接编辑，降采样、移除离群点
2. 2d地图编辑————使用ros_map_edit功能包
```bash
# 打开地图，利用Map Eraser Tool修改地图，ctrl+加号或减号可修改画笔大小，保存地图
  source devel/setup.bash
  roslaunch ros_map_edit map_edit.lunch
```
需要确保3d地图和2d地图一致。可以通过pcd2pgm功能包(https://github.com/Hinson-A/pcd2pgm_package)

### 3. 导航
```bash
# 1.启动导航
  source devel/setup.bash
  roslaunch fastlio navigation.launch
# 2.rviz手动重定位
# 3.rviz给定目标点导航(调节move_base参数)
```
```bash
#结合语音播放
python3 point1.py
```

### 4. 启动SDK
``` bash
cd HongTu/unitee_sdk2_python/example/g1/high_level/
python3 g1_control.py enp3s0
```


