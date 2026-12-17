# labubu

借助 `labubu` 软件包，同时利用 SimpleRemote 的自定义按钮与编辑框，我们可以实现在手机上移动小车、截图、生成模型、删除模型的所有操作。

---
## 安装方法
进入 `catkin_ws` 工作目录下的源码目录，例如
```bash
cd ~/catkin_ws/src
```
运行 Git 命令，下载软件包
```bash
git clone https://github.com/taversix/labubu.git
```
在工作目录中编译，例如
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```
## 项目简介
`labubu` 软件包包含 3 个 Python 脚本、1 个 Bash 脚本和若干模型，此外还有一个 `.launch` 文件。
其中的模型与组长给我们的模型不会冲突。
| 名称 | 中文名 | 说明 |
| --- | --- | --- |
| rqt_screenshot_helper | RQT 截图工具 | 一键获取 `/cam` 话题的图像数据，并保存在指定位置；启动 `/rqt_screenshot` 服务，方便外部调用 |
| remote_rqt_connector | 遥控器-RQT截图工具 连接器 | 订阅 SimpleRemote 发布的话题，捕获按钮和编辑框事件，调用 `rqt_screenshot` 服务，实现遥控器截图 |
| new_models_manager | 新模型管理器 | 改良给定 `random_model_for_room.py` 脚本，可以指定生成一种模型/一类模型；通过新增 9 种材质，实现在 Gazebo 客户端存活的条件下删除模型；但尚不支持随机生成 3 种模型，因为与给定脚本功能重复 |
| labubu(.sh) | \ | 将软件包内的模型文件，拷贝到默认模型搜寻路径 |
| collect_pictures(.launch) | 启动：收集截图 | 集成三个 Python 脚本 |
## 使用方法
将软件包内的模型移动到默认模型搜寻路径
```bash
rosrun labubu labubu.sh
```
方便启动
```bash
roslaunch labubu collect_pictures.launch
```



