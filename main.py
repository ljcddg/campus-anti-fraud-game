import tkinter as tk
from tkinter import messagebox
import json
import os
import sys
from PIL import Image, ImageTk  # 需要安装 pillow


def resource_path(relative_path):
    """获取资源文件的绝对路径，支持开发环境和打包后的环境"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class AntiFraudGame:
    def __init__(self, root):
        self.root = root
        self.root.title("咸师反诈迷雾：深渊之恋")

        # 1. 硬件全屏适配
        self.root.attributes("-fullscreen", True)
        self.sw = self.root.winfo_screenwidth()
        self.sh = self.root.winfo_screenheight()

        self.save_file = "game_save.json"
        
        # 流式输出相关
        self.typing_text = ""
        self.typing_index = 0
        self.typing_id = None
        self.typing_speed = 50  # 打字速度（毫秒）

        # --- 加载图片资源 ---
        self.load_assets()

        # 2. 剧情分镜数据库
        # 为每个阶段标记对应的图片键名
        self.script = [
            # --- 第一幕：初遇 (使用 index.jpg) ---
            {"role": "旁白", "content": "九月的咸阳，空气中弥漫着淡淡的桂花香。", "bg": "index"},
            {"role": "旁白", "content": "你拖着沉重的行李箱穿过咸师南门，轮子在青石板上发出刺耳的摩擦声。",
             "bg": "index"},
            {"role": "心理", "content": "看着陌生的教学楼和匆忙的人群，你突然觉得，大学生活似乎比想象中更孤独。",
             "bg": "index"},
            {"role": "系统", "content": "夜晚，宿舍灯火微黄。你蜷缩在硬板床上，在表白墙发出了求助帖。", "bg": "index"},
            {"role": "系统", "content": "屏幕熄灭又亮起，一个叫“林舒”的头像出现在你的私信列表。", "bg": "index"},
            {"role": "林舒学姐", "content": "“学弟你好呀，我看你对转专业挺迷茫的？我是生科院大二的。”", "bg": "index"},
            {"role": "林舒学姐", "content": "“去年我也像你一样，在南门台阶上坐了一下午，差点因为错过面试哭鼻子。”",
             "bg": "index"},
            {"role": "林舒学姐", "content": "“这是我当时整理的避坑指南，发你看看？希望能帮到你。”", "bg": "index"},

            # --- 第二幕：升温 (使用 pg1.jpg 图书馆) ---
            {"role": "旁白", "content": "接下来的半个月，‘林舒学姐’成了你手机里最活跃的符号。", "bg": "pg1"},
            {"role": "林舒学姐", "content": "“快去二食堂，砂锅阿姨今天多给了我两块肉，今天一定有好事发生！”", "bg": "pg1"},
            {"role": "心理", "content": "这种琐碎的关怀让你产生了一种错觉——仿佛有人正温柔地注视着你。", "bg": "pg1"},
            {"role": "林舒学姐", "content": "“学弟，看你朋友圈说感冒了？我在存包柜给你留了梨汤，记得取。”", "bg": "pg1"},
            {"role": "旁白", "content": "你在那个长满苔藓的石凳上找到了梨汤，杯壁还是温热的。", "bg": "pg1"},
            {"role": "心理", "content": "虽然自始至终没见过面，但那种‘被人在意’的归属感让你彻底沦陷。", "bg": "pg1"},
            {"type": "choice", "content": "面对学姐的善意，你决定：", "bg": "pg1", "options": [
                {"text": "【情感回应】“学姐你对我太好了，等我面试过了，一定请你吃大餐！”", "next": 15},
                {"text": "【理性回馈】“总是麻烦你真不好意思，我转红包给你吧。”", "next": 16}
            ]},
            {"role": "林舒学姐", "content": "“嘻嘻，那你可记住了，我要吃校门口最贵的那家烤肉哦。”", "bg": "pg1",
             "jump": 17},
            {"role": "林舒学姐", "content": "“跟我还客气什么？你要是转钱，我可就真生气了。”", "bg": "pg1", "jump": 17},

            # --- 第三幕：变故 (使用 pg2.jpg 昏暗小径) ---
            {"role": "系统", "content": "平静的日子在周五深夜被彻底撕裂。", "bg": "pg2"},
            {"role": "系统", "content": "林舒消失了整整 24 小时。所有的消息，都像石沉大海。", "bg": "pg2"},
            {"role": "旁白", "content": "深夜一点，手机剧烈震动。屏幕里是火车站冷清的候车厅。", "bg": "pg2"},
            {"role": "林舒学姐", "content": "“对不起……我爸赌博输掉了家里最后的房子，那些人现在来学校找我……”",
             "bg": "pg2"},
            {"role": "林舒学姐", "content": "“我办了退学，就在火车站，打算去南方打工。这辈子，可能只有你对我这么好了。”",
             "bg": "pg2"},
            {"role": "林舒学姐", "content": "“学弟，忘了我吧。照顾好自己。”", "bg": "pg2"},
            {"role": "心理", "content": "电话那头传来压抑的抽泣声。你的热血瞬间涌上脑门。", "bg": "pg2"},

            # --- 第四幕：抉择 (使用 pg3.jpg 渭河/车站结局) ---
            {"type": "choice", "content": "【紧急时刻】学姐就在候车厅，再过五分钟火车就要开了。你会：", "bg": "pg2",
             "options": [
                 {"text": "【倾其所有】“别走！差多少钱？我攒了五千块生活费，现在就转给你！你买票回来！”", "next": 25},
                 {"text": "【理智底线】“你冷静点！发个定位！我这就去报警，相信学校和警察！”", "next": 27}
             ]},

            # --- 最终结局 ---
            {"role": "真相", "content": "【转账成功】。头像瞬间变灰，你被拉黑了。所谓的梨汤，不过是骗子花15元叫的外卖。",
             "bg": "pg3"},
            {"role": "真相", "content": "—— 结局：梦碎深渊 ——", "bg": "pg3", "jump": -1},
            {"role": "林舒学姐", "content": "“报警？你要害死我吗！你太自私了！再见！”", "bg": "pg2"},
            {"role": "安全感", "content": "对方拉黑了你，但钱保住了。第二天查证，根本没有叫林舒的学姐。", "bg": "index"},
            {"role": "安全感", "content": "—— 结局：理性的胜利 ——", "bg": "index", "jump": -1}
        ]

        self.idx = 0
        self.canvas = tk.Canvas(self.root, width=self.sw, height=self.sh, bg="#0f0e17", highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.next_scene)

        self.render_menu()

    def load_assets(self):
        """预加载并缩放所有背景图"""
        self.images = {}
        paths = {
            "index": "assets/index.jpg",
            "pg1": "assets/pg1.jpg",
            "pg2": "assets/pg2.jpg",
            "pg3": "assets/pg3.jpg"
        }
        for key, path in paths.items():
            try:
                img = Image.open(resource_path(path))
                img = img.resize((self.sw, self.sh), Image.Resampling.LANCZOS)
                self.images[key] = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"无法加载图片 {path}: {e}")
                # 如果加载失败，创建一个纯色占位图
                placeholder = Image.new('RGB', (self.sw, self.sh), color='#1a1c2c')
                self.images[key] = ImageTk.PhotoImage(placeholder)

    def save_game(self):
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump({"idx": self.idx}, f)
            messagebox.showinfo("存档成功", "当前剧情已成功保存。")
        except Exception as e:
            messagebox.showerror("存档失败", f"错误: {e}")

    def load_game(self):
        if os.path.exists(self.save_file):
            with open(self.save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.idx = data.get("idx", 0)
            self.render_frame()
        else:
            messagebox.showwarning("提示", "未找到存档记录。")

    def render_menu(self):
        self.idx = -2
        self.clear_all_widgets()
        self.canvas.delete("all")

        # 菜单背景使用 index.jpg
        self.canvas.create_image(0, 0, image=self.images["index"], anchor="nw")

        # 黑色半透明遮罩让文字更清晰
        self.canvas.create_rectangle(0, 0, self.sw, self.sh, fill="black", stipple="gray50")

        self.canvas.create_text(self.sw / 2, self.sh * 0.3, text="咸师反诈迷雾", fill="#ff8906",
                                font=("黑体", 80, "bold"))

        btn_y = 0.5
        buttons = [
            ("开启新演练", self.start_game),
            ("继续上次演练", self.load_game),
            ("安全退出游戏", self.quit_game)
        ]

        for text, cmd in buttons:
            btn = tk.Label(self.root, text=text, font=("黑体", 20), bg="#2d3436", fg="white", padx=50, pady=15,
                           cursor="hand2", width=20)
            btn.bind("<Button-1>", lambda e, c=cmd: c())
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#ff8906"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#2d3436"))
            self.canvas.create_window(self.sw / 2, self.sh * btn_y, window=btn)
            btn_y += 0.12

    def render_frame(self):
        self.clear_all_widgets()
        self.canvas.delete("all")

        if self.idx == -1 or self.idx >= len(self.script):
            self.render_menu()
            return

        node = self.script[self.idx]

        # --- 核心：根据剧情节点渲染对应的背景图 ---
        bg_key = node.get("bg", "index")
        self.canvas.create_image(0, 0, image=self.images[bg_key], anchor="nw")

        # 渲染顶部控制条
        self.render_control_bar()

        # 对话框遮罩（稍微透明一点以展示背景）
        m, h = 80, 250
        self.canvas.create_rectangle(m, self.sh - h - m, self.sw - m, self.sh - m, fill="black", stipple="gray75",
                                     outline="#ff8906", width=2)

        if node.get("type") == "choice":
            self.canvas.create_text(self.sw / 2, self.sh * 0.2, text=node["content"], fill="white",
                                    font=("微软雅黑", 24, "bold"), width=self.sw - 200, justify="center")
            for i, opt in enumerate(node["options"]):
                btn_w = int(self.sw * 0.6)
                btn = tk.Label(self.root, text=opt["text"], font=("微软雅黑", 18), bg="#2d3436", fg="white",
                               padx=20, pady=20, wraplength=btn_w - 50, justify="center", cursor="hand2")
                btn.bind("<Button-1>", lambda e, o=opt: self.go_to(o["next"]))
                btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#ff8906"))
                btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#2d3436"))
                self.canvas.create_window(self.sw / 2, self.sh * 0.45 + i * 150, window=btn, width=btn_w)
        else:
            name = node.get("role", "旁白")
            name_color = "#ff8906" if name != "旁白" else "#71717a"
            self.canvas.create_text(m + 50, self.sh - h - 15, text=f"【{name}】", fill=name_color,
                                    font=("微软雅黑", 22, "bold"), anchor="nw")
            
            self.typing_text = node["content"]
            self.typing_index = 0
            
            self.content_text_id = self.canvas.create_text(m + 50, self.sh - h + 60, text="", fill="white", 
                                                          font=("微软雅黑", 20), anchor="nw", width=self.sw - 250)
            self.cursor_text_id = self.canvas.create_text(m + 50, self.sh - h + 60, text="|", fill="#ff8906", 
                                                          font=("微软雅黑", 20), anchor="nw")
            
            self.start_typing()

    def start_typing(self):
        if self.typing_id:
            self.root.after_cancel(self.typing_id)
        
        self.typing_index = 0
        self.typing()
    
    def typing(self):
        if self.typing_index < len(self.typing_text):
            self.typing_index += 1
            current_text = self.typing_text[:self.typing_index]
            self.canvas.itemconfig(self.content_text_id, text=current_text)
            self.canvas.coords(self.cursor_text_id, 
                              self.canvas.bbox(self.content_text_id)[2], 
                              self.canvas.bbox(self.content_text_id)[1])
            self.typing_id = self.root.after(self.typing_speed, self.typing)
        else:
            self.canvas.delete(self.cursor_text_id)
            m = 80
            self.canvas.create_text(self.sw - 180, self.sh - 120, text="▼ 点击继续", fill="#71717a",
                                    font=("微软雅黑", 14))

    def render_control_bar(self):
        save_btn = tk.Label(self.root, text="💾 存档", font=("微软雅黑", 12), bg="#444", fg="white", padx=10, pady=5,
                            cursor="hand2")
        save_btn.bind("<Button-1>", lambda e: self.save_game())
        self.canvas.create_window(self.sw - 160, 40, window=save_btn)

        menu_btn = tk.Label(self.root, text="🏠 菜单", font=("微软雅黑", 12), bg="#444", fg="white", padx=10, pady=5,
                            cursor="hand2")
        menu_btn.bind("<Button-1>", lambda e: self.confirm_to_menu())
        self.canvas.create_window(self.sw - 70, 40, window=menu_btn)

    def start_game(self):
        self.idx = 0
        self.render_frame()

    def next_scene(self, event):
        if self.idx < 0: return
        node = self.script[self.idx]
        if node.get("type") != "choice":
            if self.typing_id and self.typing_index < len(self.typing_text):
                self.skip_typing()
            else:
                if "jump" in node:
                    self.idx = node["jump"]
                else:
                    self.idx += 1
                self.render_frame()
    
    def skip_typing(self):
        if self.typing_id:
            self.root.after_cancel(self.typing_id)
            self.typing_id = None
        
        self.canvas.itemconfig(self.content_text_id, text=self.typing_text)
        self.canvas.delete(self.cursor_text_id)
        m = 80
        self.canvas.create_text(self.sw - 180, self.sh - 120, text="▼ 点击继续", fill="#71717a",
                                font=("微软雅黑", 14))

    def go_to(self, target):
        self.idx = target
        self.render_frame()

    def confirm_to_menu(self):
        if messagebox.askyesno("提示", "确定要返回主菜单吗？"):
            self.render_menu()

    def quit_game(self):
        if messagebox.askyesno("退出确认", "确定要离开咸师反诈迷雾吗？"):
            self.root.destroy()

    def clear_all_widgets(self):
        for w in self.root.winfo_children():
            if isinstance(w, tk.Label):
                w.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    # 隐藏控制台图标（可选）
    # root.iconbitmap('your_icon.ico')
    game = AntiFraudGame(root)
    root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))
    root.mainloop()