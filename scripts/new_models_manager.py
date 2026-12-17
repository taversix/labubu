#!/usr/bin/env python3
# 新的模型管理器：加载指定模型、加载一类模型

import rospy
import sys
import random
from pathlib import Path
from gazebo_msgs.srv import SpawnModel, DeleteModel, GetWorldProperties
from std_msgs.msg import Empty, String
from geometry_msgs.msg import Pose

MODELS_DIR = Path.home() / ".gazebo/models/labubu_models"

MODELS = {
    "菜椒":   ("vegetable", "pepper"),
    "西红柿": ("vegetable", "tomato"),
    "土豆":   ("vegetable", "potato"),
    "西瓜":   ("fruit", "watermelon"),
    "苹果":   ("fruit", "apple"),
    "香蕉":   ("fruit", "banana"),
    "可乐":   ("dessert", "coke"),
    "牛奶":   ("dessert", "milk"),
    "蛋糕":   ("dessert", "cake"),
}

CATEGORIES = {
    "蔬菜": ["菜椒", "西红柿", "土豆"],
    "水果": ["西瓜", "苹果", "香蕉"],
    "甜品": ["可乐", "牛奶", "蛋糕"],
}

ROOMS = [
    ("A", (2.30, 2.80), (-2.47, -1.97)),
    ("B", (0.75, 1.25), (-1.75, -1.25)),
    ("C", (0.75, 1.25), (-3.23, -2.73)),
]

"""
Service	                        功能
----------------------------    -------------------
/gazebo/spawn_sdf_model	        生成 SDF 模型
/gazebo/delete_model	        删除模型
/gazebo/set_model_state	        设置模型状态
/gazebo/get_model_state	        获取模型状态
/gazebo/get_world_properties	获取世界属性及模型列表
----------------------------    -------------------
"""

# 删除模型回调
def on_del(msg):
    # 获取所有模型实例的名称
    instances = get_prop_client().model_names
    # 遍历模型实例名称
    for instance in instances:
        # 删除所有老生成脚本和新生成脚本生成的模型
        if instance.startswith(("fruit", "vage", "dessert", "new_fruit", "new_vegetable", "new_dessert")):
            # 不做数量审查，直接删除
            ret = del_client(instance).success
            print(f"删除 {instance}{' 成功' if ret else ' 失败'}")

# 生成模型回调（AI）
def on_spawn(msg):
    t = msg.data.strip()
    # 确定三个房间各自的模型
    if t in MODELS:
        selected = [t] * 3
    elif t in CATEGORIES:
        selected = CATEGORIES[t]
    else:
        rospy.logerr(f"未知模型或类别：{t}")
        return
    # 提前读取所需的 SDF
    try:
        model_xmls = {}
        for item in set(selected):
            _, name = MODELS[item]
            path = MODELS_DIR / f"{name}.sdf"
            model_xmls[item] = path.read_text(encoding="utf-8")
    except OSError as e:
        rospy.logerr(f"读取模型文件失败：{e}")
        return
    # 依次生成三个房间的模型
    for item, (room, x_range, y_range) in zip(selected, ROOMS):
        category, name = MODELS[item]
        instance = f"new_{category}_{name}_{room}"
        pose = Pose()
        pose.position.x = random.uniform(*x_range)
        pose.position.y = random.uniform(*y_range)
        pose.position.z = 0.0
        pose.orientation.w = 1.0
        try:
            ret = spawn_client(
                instance,
                model_xmls[item],
                "",
                pose,
                "world"
            )
            if ret.success:
                rospy.loginfo(f"房间 {room}：生成 {item} 成功")
            else:
                rospy.logerr(f"生成 {instance} 失败：{ret.status_message}")
        except rospy.ServiceException as e:
            rospy.logerr(f"生成 {instance} 时发生服务异常：{e}")

# 判断节点数量，确定启动方式
is_daemon = False
args = rospy.myargv(sys.argv)
if len(args) == 1:
    is_daemon = True
elif len(args) == 2:
    is_daemon = False
else:
    rospy.logerr("参数数量错误！")
    sys.exit(1)
# 初始化节点
rospy.init_node("new_models_manager", anonymous=not is_daemon)
# 创建客户端
spawn_client = rospy.ServiceProxy("/gazebo/spawn_sdf_model", SpawnModel)
del_client = rospy.ServiceProxy("/gazebo/delete_model", DeleteModel)
get_prop_client = rospy.ServiceProxy("/gazebo/get_world_properties", GetWorldProperties)
# 启动
rospy.logwarn("正在等待 Gazebo 服务可用……")
spawn_client.wait_for_service()
del_client.wait_for_service()
get_prop_client.wait_for_service()
rospy.logwarn("完成")
# 根据参数数量判断是否监听
if is_daemon:
    # 创建加载模型请求、删除模型请求订阅者
    del_sub = rospy.Subscriber("~del", Empty, on_del)
    spawn_sub = rospy.Subscriber("~spawn", String, on_spawn)
    # 监听话题
    rospy.spin()
else:
    cmd = sys.argv[1]
    if cmd in ("del", "kill", "删除"):
        on_del(Empty())
    else:
        on_spawn(String(data=cmd))