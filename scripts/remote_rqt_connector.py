#!/usr/bin/env python3
# 遥控器-RQT截图工具 连接器

import rospy
from std_msgs.msg import Int32, String, Empty
from std_srvs.srv import Trigger

I_AM_TIRED = [
    "蔬菜", "菜椒", "西红柿", "土豆",
    "水果", "西瓜", "苹果", "香蕉",
    "甜品", "可乐", "牛奶", "蛋糕",
]

is_spawning = False

# 按钮回调
def on_button(msg):
    id = msg.data
    # 按钮 1 被按下，拍照
    if id == 1:
        print("按钮 1 被按下：RQT-ImageView 截图")
        res = rqt_screenshot_client()
        if not res.success:
            rospy.logwarn("截图失败！", res.message)
    # 按钮 2 被按下，删除所有模型
    if id == 2:
        while(is_spawning):
            pass
        print("按钮 2 被按下：删除所有模型")
        del_msg = Empty()
        del_pub.publish(del_msg)
    # 按钮 3 被按下，无
    if id == 3:
        print("按钮 3 被按下：无事件")

# 文本回调
def on_text(msg):
    is_spawning = True
    text = msg.data
    if text in I_AM_TIRED:
        spawn_pub.publish(msg)
    rospy.sleep(3)
    is_spawning = False

# 初始化节点
rospy.init_node("remote_rqt_connector")
# 创建客户端
rospy.logwarn("遥控器-RQT截图工具 连接器打开成功，正在等待工具服务...")
rqt_screenshot_client = rospy.ServiceProxy("/rqt_screenshot", Trigger)
rqt_screenshot_client.wait_for_service()
rospy.logwarn("完成")
# 创建话题发布者，对接 new_models_manager
spawn_pub = rospy.Publisher("/new_models_manager/spawn", String, queue_size=4)
del_pub = rospy.Publisher("/new_models_manager/del", Empty, queue_size=4)
# 创建话题订阅者，对接 tav_simple_remote
button_sub = rospy.Subscriber("/tav_simple_remote/button", Int32, on_button)
text_sub = rospy.Subscriber("/tav_simple_remote/text", String, on_text)
# 监听事件
rospy.spin()


