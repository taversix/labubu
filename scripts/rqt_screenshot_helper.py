#!/usr/bin/env python3
"""从 ROS 1 的 /cam 图像话题手动采集 PNG。"""

from datetime import datetime
from pathlib import Path
from queue import Empty, Queue
from tempfile import TemporaryDirectory
from threading import Lock, Thread

try:
    import tkinter as tk
    from tkinter import filedialog, ttk
except ImportError:
    raise SystemExit("缺少 Tkinter，请安装 python3-tk。") from None

try:
    import cv2
    import rospy
    from cv_bridge import CvBridge
    from sensor_msgs.msg import Image
    from std_srvs.srv import Trigger, TriggerResponse
except ImportError as error:
    raise SystemExit(f"请先加载 ROS 1 环境并安装图像依赖。\n{error}") from None


IMAGE_TOPIC = "/cam"
SCREENSHOT_SERVICE = "/rqt_screenshot"


class ImageCollector:
    def __init__(self, root):
        self.root = root
        self.directory = None
        self.results = Queue()
        self.capture_lock = Lock()
        self.topic = rospy.resolve_name(IMAGE_TOPIC)
        self.topmost = tk.BooleanVar(root, value=True)
        self.status = tk.StringVar(root, value=f"图像话题 {self.topic}，请选择保存位置。")

        root.title("ROS 图像采集")
        root.resizable(False, False)
        self.set_topmost()

        panel = ttk.Frame(root, padding=12)
        panel.pack()
        buttons = ttk.Frame(panel)
        buttons.pack(fill="x")
        self.folder_button = ttk.Button(buttons, text="选择保存位置", command=self.choose_directory)
        self.folder_button.pack(side="left", padx=(0, 6))
        self.capture_button = ttk.Button(buttons, text="截图", command=self.capture, state="disabled")
        self.capture_button.pack(side="left", padx=(0, 6))
        ttk.Checkbutton(buttons, text="置顶", variable=self.topmost, command=self.set_topmost).pack(side="left")
        ttk.Button(buttons, text="退出", command=root.destroy).pack(side="right", padx=(12, 0))

        self.folder_label = ttk.Label(panel, text="保存位置未选择", wraplength=380)
        self.folder_label.pack(anchor="w", pady=(8, 0))
        ttk.Label(panel, textvariable=self.status, wraplength=380).pack(anchor="w", pady=(4, 0))
        self.service = rospy.Service(SCREENSHOT_SERVICE, Trigger, self.handle_trigger)

    def set_topmost(self):
        self.root.attributes("-topmost", self.topmost.get())

    def choose_directory(self):
        folder = filedialog.askdirectory(
            parent=self.root, mustexist=True, initialdir=self.directory or Path.home()
        )
        if not folder:
            return
        directory = Path(folder)
        if not directory.is_dir():
            self.status.set("请选择一个已有的文件夹。")
            return
        self.directory = directory
        self.folder_label.configure(text=f"保存位置 {directory}")
        self.capture_button.state(["!disabled"])
        self.status.set(f"图像话题 {self.topic}，可以截图。")

    def capture(self):
        self.capture_button.state(["disabled"])
        self.folder_button.state(["disabled"])
        self.status.set(f"等待 {self.topic} 的下一帧…")
        Thread(target=self.capture_from_button, args=(self.directory,)).start()
        self.root.after(50, self.show_result)

    def capture_from_button(self, directory):
        response = self.save_next_image(directory)
        self.results.put(response)

    def handle_trigger(self, _request):
        return self.save_next_image(self.directory)

    def save_next_image(self, directory):
        with self.capture_lock:
            try:
                if directory is None or not directory.is_dir():
                    return TriggerResponse(success=False, message="请先选择一个已有的保存文件夹。")
                message = rospy.wait_for_message(IMAGE_TOPIC, Image, timeout=3.0)
                image = CvBridge().imgmsg_to_cv2(message, desired_encoding="bgr8")
                destination = directory / f"image_{datetime.now():%Y%m%d_%H%M%S_%f}.png"
                with TemporaryDirectory(dir=directory) as staging:
                    png = Path(staging) / destination.name
                    if not cv2.imwrite(str(png), image):
                        raise OSError("无法写入 PNG 文件。")
                    png.replace(destination)
            except rospy.ROSException as error:
                return TriggerResponse(success=False, message=f"没有收到 {self.topic} 的图像。{error}")
            except Exception as error:
                return TriggerResponse(success=False, message=f"保存失败。{error}")
            return TriggerResponse(success=True, message=str(destination))

    def show_result(self):
        try:
            result = self.results.get_nowait()
        except Empty:
            self.root.after(50, self.show_result)
            return
        self.status.set(f"已保存 {Path(result.message).name}" if result.success else result.message)
        self.folder_button.state(["!disabled"])
        self.capture_button.state(["!disabled"])


def main():
    rospy.init_node("image_collector", anonymous=True)
    try:
        root = tk.Tk()
        ImageCollector(root)
        root.mainloop()
    finally:
        rospy.signal_shutdown("图像采集窗口已退出")


if __name__ == "__main__":
    main()
