import tkinter as tk
from tkinter import messagebox
import json
import os
import sys
from PIL import Image, ImageTk  # 需要安装 pillow
import pygame  # 用于播放背景音乐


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
        self.settings_file = ".claude/settings.local.json"
        self.bgm_volume = self.load_bgm_volume()  # 从配置文件加载音量

        # 流式输出相关
        self.typing_text = ""
        self.typing_index = 0
        self.typing_id = None
        self.typing_speed = 50  # 打字速度（毫秒）

        # 自动播放相关
        self.auto_play = False  # 自动播放状态
        self.auto_play_id = None  # 自动播放定时器ID
        self.auto_play_delay = 2000  # 自动继续延迟（毫秒）

        # 多结局系统状态
        self.flags = set()            # 标记集合：追踪玩家选择
        self.clues_collected = []     # 收集的隐藏线索
        self.money_lost = 0           # 累计损失金额
        self.current_ending = None    # 当前结局ID

        # --- 加载图片资源 ---
        self.load_assets()

        # --- 初始化并播放背景音乐 ---
        self.init_bgm()

        # 2. 剧情分镜数据库
        # 索引结构说明：
        # 0-9:   第一幕：初遇（10节点，含hidden_clue_1）
        # 10-17: 第二幕：升温（8节点，含hidden_clue_2）
        # 18:    第一选择（3选项，都跳到19）
        # 19-30: 第三幕：变故（12节点，含hidden_clue_3）
        # 31:    第二选择（2选项：all_in跳32，report跳41）
        # 32-39: 结局1：梦碎深渊（8节点）
        # 40-48: 结局2：理性胜利（9节点）
        # 49-57: 结局3暧昧陷阱前半（9节点）
        # 58-59: 结局3第二次选择（2选项，都跳60）
        # 60-66: 结局3后半（7节点）
        # 67-68: 结局3第三次选择（2选项，都跳69）
        # 69-75: 结局3结局部分（7节点）
        # 76-86: 结局4：反诈先锋（11节点）
        # 87-101: 结局5：迷雾真相（15节点）
        self.script = [
            # --- 第一幕：初遇 (使用 index.jpg) ---
            {"role": "旁白", "content": "九月的咸阳，空气中弥漫着淡淡的桂花香。", "bg": "index"},
            {"role": "旁白", "content": "你拖着沉重的行李箱穿过咸师南门，轮子在青石板上发出刺耳的摩擦声。", "bg": "index"},
            {"role": "心理", "content": "看着陌生的教学楼和匆忙的人群，你突然觉得，大学生活似乎比想象中更孤独。", "bg": "index"},
            {"role": "旁白", "content": "你注意到学姐说的\"南门台阶\"，但你在校园里从未见过这个地方。", "bg": "index", "hidden_clue": "clue_1"},
            {"role": "系统", "content": "夜晚，宿舍灯火微黄。你蜷缩在硬板床上，在表白墙发出了求助帖。", "bg": "index"},
            {"role": "系统", "content": "屏幕熄灭又亮起，一个叫\"林舒\"的头像出现在你的私信列表。", "bg": "index"},
            {"role": "林舒学姐", "content": "\"学弟你好呀，我看你对转专业挺迷茫的？我是生科院大二的。\"", "bg": "index"},
            {"role": "林舒学姐", "content": "\"去年我也像你一样，在南门台阶上坐了一下午，差点因为错过面试哭鼻子。\"", "bg": "index"},
            {"role": "林舒学姐", "content": "\"这是我当时整理的避坑指南，发你看看？希望能帮到你。\"", "bg": "index"},

            # --- 第二幕：升温 (使用 pg1.jpg 图书馆) ---
            {"role": "旁白", "content": "接下来的半个月，\'林舒学姐\'成了你手机里最活跃的符号。", "bg": "pg1"},
            {"role": "林舒学姐", "content": "\"快去二食堂，砂锅阿姨今天多给了我两块肉，今天一定有好事发生！\"", "bg": "pg1"},
            {"role": "心理", "content": "这种琐碎的关怀让你产生了一种错觉——仿佛有人正温柔地注视着你。", "bg": "pg1"},
            {"role": "林舒学姐", "content": "\"对了学弟，我生日是2月30号哦，到时候记得给我发生日祝福～\"", "bg": "pg1", "hidden_clue": "clue_2"},
            {"role": "林舒学姐", "content": "\"学弟，看你朋友圈说感冒了？我在存包柜给你留了梨汤，记得取。\"", "bg": "pg1"},
            {"role": "旁白", "content": "你在那个长满苔藓的石凳上找到了梨汤，杯壁还是温热的。", "bg": "pg1"},
            {"role": "心理", "content": "虽然自始至终没见过面，但那种\'被人在意\'的归属感让你彻底沦陷。", "bg": "pg1"},
            # --- 第一选择：面对学姐的善意，你决定 ---
            {"type": "choice", "content": "面对学姐的善意，你决定：", "bg": "pg1", "options": [
                {"text": "【情感回应】\"学姐你对我太好了，等我面试过了，一定请你吃大餐！\"", "next": 19, "set_flag": "emotional"},
                {"text": "【理性回馈】\"总是麻烦你真不好意思，我转红包给你吧。\"", "next": 19, "set_flag": "rational"},
                {"text": "【保持距离】\"谢谢学姐，但我刚来学校想先专注适应，不太好意思收礼物。\"", "next": 19, "set_flag": "keep_distance"}
            ]},

            # --- 第三幕：变故 (使用 pg2.jpg 昏暗小径) ---
            {"role": "系统", "content": "平静的日子在周五深夜被彻底撕裂。", "bg": "pg2"},
            {"role": "系统", "content": "林舒消失了整整 24 小时。所有的消息，都像石沉大海。", "bg": "pg2"},
            {"role": "旁白", "content": "深夜一点，手机剧烈震动。屏幕里是火车站冷清的候车厅。", "bg": "pg2"},
            {"role": "林舒学姐", "content": "\"对不起……我爸赌博输掉了家里最后的房子，那些人现在来学校找我……\"", "bg": "pg2"},
            {"role": "林舒学姐", "content": "\"我办了退学，就在火车站，打算去南方打工。这辈子，可能只有你对我这么好了。\"", "bg": "pg2"},
            {"role": "旁白", "content": "你隐约听到电话那头传来车站广播：\"本次列车终点站——新城南站。\"", "bg": "pg2", "hidden_clue": "clue_3"},
            {"role": "林舒学姐", "content": "\"学弟，忘了我吧。照顾好自己。\"", "bg": "pg2"},
            {"role": "心理", "content": "电话那头传来压抑的抽泣声。你的热血瞬间涌上脑门。", "bg": "pg2"},
            # --- 第二选择：紧急时刻 ---
            {"type": "choice", "content": "【紧急时刻】学姐就在候车厅，再过五分钟火车就要开了。你会：", "bg": "pg2", "options": [
                {"text": "【倾其所有】\"别走！差多少钱？我攒了五千块生活费，现在就转给你！\"", "next": 26, "set_flag": "all_in"},
                {"text": "【理智底线】\"你冷静点！发个定位！我这就去报警，相信学校和警察！\"", "next": 34, "set_flag": "report"},
                {"text": "【寻求帮助】\"学姐你别急，我认识一个反诈社团的前辈，我先帮你问问！\"", "next": 75, "set_flag": "seek_help"}
            ]},

            # --- 结局1：梦碎深渊（完全被骗）--- 索引26-33
            {"role": "旁白", "content": "你颤抖着点击了转账。五千大洋，一瞬间消失在那个灰色的头像里。", "bg": "pg3"},
            {"role": "系统", "content": "转账成功的提示音响起，你的心跳快得像要冲出胸腔。", "bg": "pg3"},
            {"role": "旁白", "content": "然后，你被拉黑了。", "bg": "pg3"},
            {"role": "真相", "content": "那个头像瞬间变灰，你发现无论怎么发消息都显示\"对方已开启好友验证\"。", "bg": "pg3"},
            {"role": "真相", "content": "所谓的梨汤，不过是骗子花15元叫的外卖。", "bg": "pg3"},
            {"role": "真相", "content": "所谓的学姐，根本不存在于咸师的任何学籍系统里。", "bg": "pg3"},
            {"role": "旁白", "content": "你蹲在宿舍的角落里，久久不能动弹。", "bg": "pg3"},
            {"type": "ending", "ending_id": "dream_shatter", "ending_name": "梦碎深渊", "ending_type": "bad",
             "content": "那笔生活费，是你省吃俭用攒下的梦想。\n现在，它们连同那个虚构的学姐，一起消失了。\n\n—— 结局：梦碎深渊 ——\n\n💀 这是一个关于贪婪与单纯的故事。\n有时候，真正的陷阱不是别人，而是我们愿意相信的那份\"善意\"。"},

            # --- 结局2：理性的胜利（报警，识破骗局）--- 索引34-42
            {"role": "你", "content": "\"学姐你冷静点，我这就报警！\"", "bg": "pg2"},
            {"role": "林舒学姐", "content": "\"报警？你要害死我吗！你太自私了！再见！\"", "bg": "pg2"},
            {"role": "系统", "content": "电话那头突然传来忙音。学姐把你拉黑了。", "bg": "pg2"},
            {"role": "旁白", "content": "但奇怪的是——你并没有损失一分钱。", "bg": "index"},
            {"role": "旁白", "content": "第二天，你和导员一起去了派出所报案。", "bg": "index"},
            {"role": "真相", "content": "民警告诉你，这是一个典型的\"杀猪盘\"诈骗团伙。", "bg": "index"},
            {"role": "真相", "content": "你的及时报警，帮助警方锁定了犯罪嫌疑人。", "bg": "index"},
            {"role": "旁白", "content": "虽然钱没丢，但你的心里还是有些不是滋味。", "bg": "index"},
            {"type": "ending", "ending_id": "rational_victory", "ending_name": "理性的胜利", "ending_type": "good",
             "content": "你没有被冲动冲昏头脑。\n在关键时刻，你选择了相信制度和法律。\n\n—— 结局：理性的胜利 ——\n\n🏆 恭喜你！你成功识破了一场电信诈骗。\n反诈之路漫漫，愿你始终保持这份清醒与理智。"},

            # --- 结局3：暧昧陷阱（多次借钱，少量损失）--- 索引43-75
            # 第一阶段：转2000
            {"role": "你", "content": "\"学姐你别急，我这里还有点生活费，先给你转2000应个急。\"", "bg": "pg2"},
            {"role": "林舒学姐", "content": "\"学弟，谢谢你……我真的没看错人。\"", "bg": "pg2"},
            {"role": "系统", "content": "【转账2000元】", "bg": "pg2", "set_money": 2000},
            {"role": "旁白", "content": "三天后，学姐又联系了你。", "bg": "pg1"},
            {"role": "林舒学姐", "content": "\"学弟，我到南方了，但这边的房租要预付……能再借我1500吗？\"", "bg": "pg1"},
            {"role": "心理", "content": "你已经转了2000了……但万一她真的需要帮助呢？", "bg": "pg1"},
            # 第二次选择
            {"type": "choice", "content": "学姐又要借钱，这次你会：", "bg": "pg1", "options": [
                {"text": "【继续帮忙】\"好吧，我再转你1500。\"", "next": 50, "set_money": 1500},
                {"text": "【委婉拒绝】\"学姐不好意思，我的生活费也不多了……\"", "next": 61}
            ]},
            # 第二阶段：再借1500后
            {"role": "旁白", "content": "又过了一周，学姐说找到了工作，但需要置办工装。", "bg": "pg1"},
            {"role": "林舒学姐", "content": "\"学弟，能再借800吗？下个月我一定还你。\"", "bg": "pg1"},
            {"role": "心理", "content": "你已经累计转了3500了……这真的是学姐吗？", "bg": "pg1"},
            # 第三次选择
            {"type": "choice", "content": "这是第三次借款请求了：", "bg": "pg1", "options": [
                {"text": "【继续信任】\"好吧，最后一次了哦。\"", "next": 54, "set_money": 800},
                {"text": "【产生怀疑】\"学姐，我们语音视频一下吧？\"", "next": 65}
            ]},
            # 第三阶段：再借800
            {"role": "系统", "content": "你转账了800元。", "bg": "pg2", "set_money": 800},
            {"role": "系统", "content": "对方没有回应。", "bg": "pg2"},
            {"role": "系统", "content": "你等了一天、两天、三天……", "bg": "pg2"},
            {"role": "系统", "content": "学姐的头像彻底从你的世界里消失了。", "bg": "pg2"},
            {"role": "真相", "content": "你最终被骗取了4300元。", "bg": "pg3"},
            {"role": "真相", "content": "那些\"等你面试成功请你吃大餐\"的承诺，永远不会兑现了。", "bg": "pg3"},
            {"type": "ending", "ending_id": "ambiguous_trap", "ending_name": "暧昧陷阱", "ending_type": "medium",
             "content": "你不是没有怀疑过。\n但每一次，你都选择了\"再相信她一次\"。\n\n—— 结局：暧昧陷阱 ——\n\n💔 累计损失：4300元\n\n诈骗最可怕的地方，不是瞬间的崩塌，\n而是一点一点消磨你的警惕，\n直到你发现自己已经一无所有。"},

            # 结局3的另一个分支：拒绝第二次借款
            {"role": "旁白", "content": "学姐没有再联系你。", "bg": "pg2"},
            {"role": "真相", "content": "那2000元就这样打了水漂。", "bg": "pg3"},
            {"role": "真相", "content": "但至少你没有继续陷进去。", "bg": "pg3"},
            {"type": "ending", "ending_id": "stop_loss", "ending_name": "及时止损", "ending_type": "medium",
             "content": "你在关键时刻选择了止损。\n虽然之前损失的2000元无法追回，\n但你阻止了更大的损失。\n\n—— 结局：及时止损 ——\n\n💔 累计损失：2000元\n\n有时候，认清现实比盲目坚持更重要。"},

            # 结局3的第三个分支：第三次选择产生怀疑
            {"role": "系统", "content": "对方没有回应。", "bg": "pg2"},
            {"role": "系统", "content": "你等了一天、两天、三天……", "bg": "pg2"},
            {"role": "系统", "content": "学姐的头像彻底从你的世界里消失了。", "bg": "pg2"},
            {"role": "真相", "content": "你最终被骗取了2000元。", "bg": "pg3"},
            {"role": "真相", "content": "如果当初没有转账那第二笔就好了……", "bg": "pg3"},
            {"type": "ending", "ending_id": "half_way", "ending_name": "半途而废", "ending_type": "medium",
             "content": "你曾有机会全身而退，但你选择了继续相信。\n最终的损失虽然不大，但教训同样深刻。\n\n—— 结局：半途而废 ——\n\n💔 累计损失：2000元\n\n不是所有的醒悟都来得足够及时。"},

            # --- 结局4：反诈先锋（协助破案）--- 索引75-85
            {"role": "你", "content": "\"学姐你别急，我认识一个反诈社团的前辈，我先帮你问问！\"", "bg": "pg2"},
            {"role": "旁白", "content": "你联系上了校反诈协会的周学长。", "bg": "pg1"},
            {"role": "周学长", "content": "\"兄弟，你这99%是被骗了！这种\"网恋+求助\"的套路是经典的\"杀猪盘\"！\"", "bg": "pg1"},
            {"role": "周学长", "content": "\"你先别打草惊蛇，继续和她聊，我们一起配合警方取证。\"", "bg": "pg1"},
            {"role": "旁白", "content": "在周学长的指导下，你假装继续配合\"林舒学姐\"。", "bg": "pg2"},
            {"role": "旁白", "content": "你\"深情\"地询问她的近况，并表示愿意提供帮助。", "bg": "pg2"},
            {"role": "林舒学姐", "content": "\"学弟，你真的太好了……我爸的手术还差5000块……\"", "bg": "pg2"},
            {"role": "旁白", "content": "你按照周学长的指导，收集了聊天记录和转账凭证。", "bg": "pg1"},
            {"role": "旁白", "content": "一周后，警方根据你提供的线索，成功捣毁了一个电信诈骗窝点！", "bg": "index"},
            {"role": "真相", "content": "那个所谓的\"林舒学姐\"，是一伙藏身在境外的诈骗集团成员。", "bg": "index"},
            {"role": "真相", "content": "你的冷静和机智，帮助警方破获了一起重大案件！", "bg": "index"},
            {"role": "旁白", "content": "咸阳市公安局对你进行了表彰。", "bg": "index"},
            {"type": "ending", "ending_id": "anti_fraud_hero", "ending_name": "反诈先锋", "ending_type": "best",
             "content": "你没有冲动行事，也没有袖手旁观。\n你选择了最聪明的方式：借助专业的力量。\n\n—— 结局：反诈先锋 ——\n\n🏆🏆🏆 恭喜达成最佳结局！\n\n你被授予「反诈先锋」荣誉称号！\n协警破案，社会正气！\n\n真正的英雄，不是以身犯险，\n而是在关键时刻做出最明智的选择。"},

            # --- 结局5：迷雾真相（隐藏结局 - 卧底反转）--- 索引88-102
            {"role": "你", "content": "\"学姐你别急，我认识一个反诈社团的前辈，我先帮你问问！\"", "bg": "pg2"},
            {"role": "旁白", "content": "你联系上了校反诈协会的周学长。", "bg": "pg1"},
            {"role": "周学长", "content": "\"哦？让我看看聊天记录……\"", "bg": "pg1"},
            {"role": "周学长", "content": "\"等等，这个\"南门台阶\"、这个\"2月30号生日\"……\"", "bg": "pg1"},
            {"role": "周学长", "content": "\"兄弟，你注意到这些细节了吗？这不是普通的诈骗！\"", "bg": "pg1"},
            {"role": "旁白", "content": "你猛然想起——南门根本没有台阶，2月也没有30号！", "bg": "pg2"},
            {"role": "旁白", "content": "这些\"破绽\"是巧合吗？还是……故意的？", "bg": "pg2"},
            {"role": "系统", "content": "就在这时，一个电话打了进来。", "bg": "index"},
            {"role": "神秘声音", "content": "\"同学你好，我是咸阳市公安局反诈中心的林警官。\"", "bg": "index"},
            {"role": "林警官", "content": "\"你是个很细心的学生。我们正在进行一个专项行动。\"", "bg": "index"},
            {"role": "林警官", "content": "\"所谓的\"林舒学姐\"，是我们专案组设计的诱饵。\"", "bg": "index"},
            {"role": "旁白", "content": "你收集到的那些线索，正是我们考验的一部分。", "bg": "index"},
            {"role": "林警官", "content": "\"你在诱惑面前保持了距离，在恐慌中发现了破绽。\"", "bg": "index"},
            {"role": "林警官", "content": "\"恭喜你通过了测试。你拥有成为反诈专员潜力！\"", "bg": "index"},
            {"role": "真相", "content": "你以为的\"杀猪盘\"，其实是一场精心设计的反诈演练。", "bg": "pg3"},
            {"role": "真相", "content": "那些\"破绽\"，是林警官故意留下的考验。", "bg": "pg3"},
            {"type": "ending", "ending_id": "truth_revealed", "ending_name": "迷雾真相", "ending_type": "hidden",
             "content": "你以为的骗局，其实是场考试。\n\n—— 隐藏结局：迷雾真相 ——\n\n🌟🌟🌟 恭喜达成隐藏结局！\n\n你被授予「反诈潜力股」荣誉称号！\n\n在信息爆炸的时代，\n最稀缺的不是信任，而是分辨真假的智慧。\n\n你证明了——你既有善良的心，也有洞察的双眼。"}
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

    def init_bgm(self):
        """初始化并循环播放背景音乐"""
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(resource_path("music/The Search - Richard Harvey.mp3"))
            pygame.mixer.music.set_volume(self.bgm_volume)
            pygame.mixer.music.play(-1)  # -1 表示循环播放
        except Exception as e:
            print(f"无法播放背景音乐: {e}")

    def load_bgm_volume(self):
        """从配置文件加载BGM音量"""
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                return settings.get("game_settings", {}).get("bgm_volume", 0.5)
        except Exception as e:
            print(f"无法读取音量设置: {e}")
            return 0.5

    def save_bgm_volume(self):
        """保存BGM音量到配置文件"""
        try:
            # 读取现有配置
            settings = {}
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
            except:
                pass

            # 更新音量设置
            if "game_settings" not in settings:
                settings["game_settings"] = {}
            settings["game_settings"]["bgm_volume"] = self.bgm_volume

            # 写入配置文件
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"无法保存音量设置: {e}")

    def set_bgm_volume(self, volume):
        """设置BGM音量"""
        self.bgm_volume = volume
        pygame.mixer.music.set_volume(volume)
        self.save_bgm_volume()  # 保存到配置文件

    def save_game(self):
        # 清除之前的提示
        if hasattr(self, 'save_hint_label'):
            self.save_hint_label.destroy()
        if hasattr(self, 'save_success_label'):
            self.save_success_label.destroy()

        # 显示保存中转圈提示
        self.save_hint_label = tk.Label(self.root, text="⏳ 保存中...", font=("微软雅黑", 12),
                                        bg="#444", fg="white", padx=10, pady=5)
        self.canvas.create_window(self.sw - 80, self.sh - 40, window=self.save_hint_label)

        def do_save():
            try:
                save_data = {
                    "idx": self.idx,
                    "flags": list(self.flags),
                    "clues": self.clues_collected,
                    "money_lost": self.money_lost
                }
                with open(self.save_file, 'w', encoding='utf-8') as f:
                    json.dump(save_data, f)

                # 销毁保存中提示
                self.save_hint_label.destroy()

                # 显示保存成功
                self.save_success_label = tk.Label(self.root, text="✓ 保存成功", font=("微软雅黑", 12),
                                                   bg="#444", fg="white", padx=10, pady=5)
                self.canvas.create_window(self.sw - 80, self.sh - 40, window=self.save_success_label)

                # 3秒后自动消失
                self.root.after(3000, lambda: self.save_success_label.destroy() if hasattr(self, 'save_success_label') else None)
            except Exception as e:
                self.save_hint_label.destroy()
                self.save_fail_label = tk.Label(self.root, text="✗ 保存失败", font=("微软雅黑", 12),
                                                bg="#ff4757", fg="white", padx=10, pady=5)
                self.canvas.create_window(self.sw - 80, self.sh - 40, window=self.save_fail_label)
                self.root.after(3000, lambda: self.save_fail_label.destroy() if hasattr(self, 'save_fail_label') else None)

        # 异步执行保存（稍微延迟一下让用户看到转圈效果）
        self.root.after(100, do_save)

    def load_game(self):
        if os.path.exists(self.save_file):
            with open(self.save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.idx = data.get("idx", 0)
                self.flags = set(data.get("flags", []))
                self.clues_collected = data.get("clues", [])
                self.money_lost = data.get("money_lost", 0)
            self.auto_play = False
            if self.auto_play_id:
                self.root.after_cancel(self.auto_play_id)
                self.auto_play_id = None
            self.render_frame()
        else:
            messagebox.showwarning("提示", "未找到存档记录。")

    def render_menu(self):
        self.idx = -2
        # 停止自动播放
        if self.auto_play_id:
            self.root.after_cancel(self.auto_play_id)
            self.auto_play_id = None
        self.auto_play = False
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
            ("游戏设置", self.render_settings),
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

        # 检查是否有隐藏线索
        if "hidden_clue" in node:
            self.clues_collected.append(node["hidden_clue"])

        # 检查是否有设置金额
        if "set_money" in node:
            self.money_lost += node["set_money"]

        # 检查是否是结局节点
        if node.get("type") == "ending":
            self.current_ending = node.get("ending_id")
            self.render_ending(node)
            return

        # --- 核心：根据剧情节点渲染对应的背景图 ---
        bg_key = node.get("bg", "index")
        self.canvas.create_image(0, 0, image=self.images[bg_key], anchor="nw")

        # 渲染顶部控制条
        self.render_control_bar()

        if node.get("type") == "choice":
            # 选择框：取消自动播放，等待用户选择
            if self.auto_play_id:
                self.root.after_cancel(self.auto_play_id)
                self.auto_play_id = None
            # 选择框：显示问题文本和选项按钮，不显示对话框
            self.canvas.create_text(self.sw / 2, self.sh * 0.2, text=node["content"], fill="white",
                                    font=("微软雅黑", 24, "bold"), width=self.sw - 200, justify="center")
            for i, opt in enumerate(node["options"]):
                # 检查选项是否有条件限制
                if "condition" in opt:
                    cond = opt["condition"]
                    if "flag" in cond and cond["flag"] not in self.flags:
                        continue
                btn_w = int(self.sw * 0.6)
                btn = tk.Label(self.root, text=opt["text"], font=("微软雅黑", 18), bg="#2d3436", fg="white",
                               padx=20, pady=20, wraplength=btn_w - 50, justify="center", cursor="hand2")
                btn.bind("<Button-1>", lambda e, o=opt: self.go_to(o["next"], o))
                btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#ff8906"))
                btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#2d3436"))
                self.canvas.create_window(self.sw / 2, self.sh * 0.45 + i * 150, window=btn, width=btn_w)
        else:
            # 对话框：创建对话框遮罩
            m, h = 80, 250
            self.canvas.create_rectangle(m, self.sh - h - m, self.sw - m, self.sh - m, fill="black", stipple="gray75",
                                         outline="#ff8906", width=2)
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

    def render_ending(self, ending_node):
        """渲染结局画面"""
        self.clear_all_widgets()
        self.canvas.delete("all")
        # 停止自动播放
        if self.auto_play_id:
            self.root.after_cancel(self.auto_play_id)
            self.auto_play_id = None
        self.auto_play = False

        bg_key = ending_node.get("bg", "index")
        self.canvas.create_image(0, 0, image=self.images[bg_key], anchor="nw")

        # 半透明黑色遮罩
        self.canvas.create_rectangle(0, 0, self.sw, self.sh, fill="black", stipple="gray75")

        # 根据结局类型设置颜色
        ending_type = ending_node.get("ending_type", "normal")
        if ending_type == "bad":
            title_color = "#ff4757"  # 红色
        elif ending_type == "good" or ending_type == "best":
            title_color = "#2ed573"  # 绿色
        elif ending_type == "hidden":
            title_color = "#ffd700"  # 金色
        else:
            title_color = "#ff8906"  # 橙色

        # 结局标题
        self.canvas.create_text(self.sw / 2, self.sh * 0.25, text=ending_node.get("ending_name", "结局"),
                                fill=title_color, font=("黑体", 60, "bold"))

        # 结局内容
        content = ending_node.get("content", "")
        self.canvas.create_text(self.sw / 2, self.sh * 0.5, text=content, fill="white",
                                font=("微软雅黑", 20), width=self.sw - 200, justify="center")

        # 返回菜单按钮
        btn_w = 300
        btn = tk.Label(self.root, text="返回主菜单", font=("微软雅黑", 18), bg="#2d3436", fg="white",
                       padx=30, pady=15, cursor="hand2")
        btn.bind("<Button-1>", lambda e: self.reset_and_return_menu())
        btn.bind("<Enter>", lambda e: btn.config(bg="#ff8906"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#2d3436"))
        self.canvas.create_window(self.sw / 2, self.sh * 0.85, window=btn, width=btn_w)

    def reset_and_return_menu(self):
        """重置游戏状态并返回菜单"""
        self.flags = set()
        self.clues_collected = []
        self.money_lost = 0
        self.current_ending = None
        self.render_menu()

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
        # 自动播放按钮
        auto_text = "⏸️ 暂停" if self.auto_play else "▶️ 自动"
        auto_btn = tk.Label(self.root, text=auto_text, font=("微软雅黑", 12), bg="#444", fg="white", padx=10, pady=5,
                            cursor="hand2")
        auto_btn.bind("<Button-1>", lambda e: self.toggle_auto_play())
        self.canvas.create_window(self.sw - 250, 40, window=auto_btn)

        save_btn = tk.Label(self.root, text="💾 存档", font=("微软雅黑", 12), bg="#444", fg="white", padx=10, pady=5,
                            cursor="hand2")
        save_btn.bind("<Button-1>", lambda e: self.save_game())
        self.canvas.create_window(self.sw - 160, 40, window=save_btn)

        settings_popup_btn = tk.Label(self.root, text="⚙️ 设置", font=("微软雅黑", 12), bg="#444", fg="white", padx=10, pady=5,
                            cursor="hand2")
        settings_popup_btn.bind("<Button-1>", lambda e: self.show_settings_popup())
        self.canvas.create_window(self.sw - 70, 40, window=settings_popup_btn)

    def start_game(self):
        # 重置游戏状态
        self.flags = set()
        self.clues_collected = []
        self.money_lost = 0
        self.current_ending = None
        self.auto_play = False
        if self.auto_play_id:
            self.root.after_cancel(self.auto_play_id)
            self.auto_play_id = None
        self.idx = 0
        self.render_frame()

    def next_scene(self, event):
        if self.idx < 0: return
        node = self.script[self.idx]
        if node.get("type") == "ending":
            return
        if node.get("type") != "choice":
            if self.typing_id and self.typing_index < len(self.typing_text):
                self.skip_typing()
                # 自动播放模式下，打字完成或跳过时自动继续
                if self.auto_play:
                    self.schedule_auto_play()
            else:
                if "jump" in node:
                    self.idx = node["jump"]
                else:
                    self.idx += 1
                self.render_frame()
                # 非选择节点自动播放
                if self.auto_play:
                    self.schedule_auto_play()

    def schedule_auto_play(self):
        """安排自动播放"""
        if self.auto_play_id:
            self.root.after_cancel(self.auto_play_id)
        self.auto_play_id = self.root.after(self.auto_play_delay, self.auto_continue)

    def auto_continue(self):
        """自动继续下一个场景"""
        if not self.auto_play:
            return
        node = self.script[self.idx]
        # 如果是选择节点或结局，停止自动播放
        if node.get("type") == "choice" or node.get("type") == "ending":
            return
        # 模拟点击继续
        if self.typing_id and self.typing_index < len(self.typing_text):
            self.skip_typing()
            self.schedule_auto_play()
        else:
            if "jump" in node:
                self.idx = node["jump"]
            else:
                self.idx += 1
            self.render_frame()
            # 继续检查下一个节点
            if self.auto_play:
                next_node = self.script[self.idx]
                if next_node.get("type") == "choice" or next_node.get("type") == "ending":
                    return
                self.schedule_auto_play()

    def toggle_auto_play(self):
        """切换自动播放状态"""
        self.auto_play = not self.auto_play
        if self.auto_play:
            # 开始自动播放，先检查当前节点
            node = self.script[self.idx]
            if node.get("type") == "choice" or node.get("type") == "ending":
                # 如果当前是选择或结局，不自动继续，等待用户选择
                pass
            elif self.typing_id and self.typing_index < len(self.typing_text):
                # 如果正在打字，跳过并继续
                self.skip_typing()
                self.schedule_auto_play()
            else:
                self.schedule_auto_play()
        else:
            # 停止自动播放
            if self.auto_play_id:
                self.root.after_cancel(self.auto_play_id)
                self.auto_play_id = None
        # 更新控制栏显示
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

    def go_to(self, target, option=None):
        # 设置标记
        if option and "set_flag" in option:
            self.flags.add(option["set_flag"])
            # 特殊处理：seek_help后根据条件分流到结局4或结局5
            if option["set_flag"] == "seek_help":
                # 如果有keep_distance标记且收集了3个线索，跳转结局5
                if "keep_distance" in self.flags and len(self.clues_collected) >= 3:
                    target = 88  # 结局5：迷雾真相
                else:
                    target = 75  # 结局4：反诈先锋
        self.idx = target
        self.render_frame()
        # 选择后如果自动播放开启，继续自动播放
        if self.auto_play:
            self.schedule_auto_play()

    def confirm_to_menu(self):
        if messagebox.askyesno("提示", "确定要返回主菜单吗？"):
            self.render_menu()

    def show_settings_popup(self):
        """显示设置弹窗，带半透明遮罩"""
        # 创建半透明遮罩层（使用canvas绘制半透明黑色）
        self.popup_canvas = tk.Canvas(self.root, width=self.sw, height=self.sh, highlightthickness=0)
        self.popup_canvas.place(x=0, y=0)
        self.popup_canvas.create_rectangle(0, 0, self.sw, self.sh, fill="#000000", stipple="gray25")

        # 弹窗容器
        popup_w, popup_h = 400, 420
        popup_x = (self.sw - popup_w) // 2
        popup_y = (self.sh - popup_h) // 2

        self.popup_frame = tk.Frame(self.root, bg="#2d3436", width=popup_w, height=popup_h, bd=2, relief="solid")
        self.popup_frame.place(x=popup_x, y=popup_y)

        # 弹窗标题
        title_label = tk.Label(self.popup_frame, text="⚙️ 设置", font=("黑体", 28, "bold"),
                               bg="#2d3436", fg="#ff8906", width=15, pady=20)
        title_label.place(x=0, y=20, width=popup_w)

        # 按钮配置
        btn_configs = [
            ("⚙️ 游戏设置", self.open_game_settings),
            ("🏠 返回主页", self.goto_menu_from_popup),
            ("▶️ 返回游戏", self.close_settings_popup),
            ("🚪 退出游戏", self.quit_game)
        ]

        for i, (text, cmd) in enumerate(btn_configs):
            btn = tk.Label(self.popup_frame, text=text, font=("微软雅黑", 18), bg="#444", fg="white",
                           padx=30, pady=15, cursor="hand2", width=18)
            btn.bind("<Button-1>", lambda e, c=cmd: c())
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#ff8906"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#444"))
            btn.place(x=75, y=100 + i * 70, width=250)

    def close_settings_popup(self):
        """关闭设置弹窗"""
        if hasattr(self, 'popup_frame'):
            self.popup_frame.destroy()
            del self.popup_frame
        if hasattr(self, 'popup_canvas'):
            self.popup_canvas.destroy()
            del self.popup_canvas

    def goto_menu_from_popup(self):
        """从弹窗返回主页"""
        self.close_settings_popup()
        self.render_menu()

    def open_game_settings(self):
        """打开游戏内设置界面"""
        self.close_settings_popup()
        self.render_settings(return_to_game=True)

    def render_settings(self, return_to_game=False):
        """渲染设置界面

        Args:
            return_to_game: 是否显示"返回游戏"按钮（True=从游戏内进入，False=从主页进入）
        """
        self.clear_all_widgets()
        self.canvas.delete("all")

        # 半透明背景
        self.canvas.create_rectangle(0, 0, self.sw, self.sh, fill="#0f0e17", stipple="gray50")

        # 标题
        self.canvas.create_text(self.sw / 2, self.sh * 0.2, text="游戏设置", fill="#ff8906",
                                font=("黑体", 60, "bold"))

        # BGM音量设置
        self.canvas.create_text(self.sw / 2 - 150, self.sh * 0.4, text="BGM音量", fill="white",
                                font=("微软雅黑", 24), anchor="e")

        # 音量滑块
        self.volume_var = tk.DoubleVar(value=self.bgm_volume * 100)
        volume_slider = tk.Scale(self.root, from_=0, to=100, orient=tk.HORIZONTAL,
                                  length=400, variable=self.volume_var,
                                  command=self.on_volume_change,
                                  bg="#2d3436", fg="white", highlightthickness=0,
                                  troughcolor="#555", activebackground="#ff8906",
                                  font=("微软雅黑", 14))
        self.canvas.create_window(self.sw / 2 + 100, self.sh * 0.4, window=volume_slider)

        # 音量数值显示
        self.volume_label = tk.Label(self.root, text=f"{int(self.bgm_volume * 100)}%",
                                     font=("微软雅黑", 20), bg="#2d3436", fg="white")
        self.canvas.create_window(self.sw / 2 + 350, self.sh * 0.4, window=self.volume_label)

        # 返回按钮 - 根据来源显示不同按钮
        if return_to_game:
            back_text = "▶️ 返回游戏"
            back_cmd = lambda: self.render_frame()
        else:
            back_text = "🏠 返回主页"
            back_cmd = self.render_menu

        back_btn = tk.Label(self.root, text=back_text, font=("黑体", 18), bg="#2d3436", fg="white",
                            padx=40, pady=10, cursor="hand2", width=15)
        back_btn.bind("<Button-1>", lambda e: back_cmd())
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg="#ff8906"))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg="#2d3436"))
        self.canvas.create_window(self.sw / 2, self.sh * 0.6, window=back_btn)

    def on_volume_change(self, value):
        """音量滑块变化时的回调"""
        volume = float(value) / 100
        self.set_bgm_volume(volume)
        self.volume_label.config(text=f"{int(volume * 100)}%")

    def quit_game(self):
        if messagebox.askyesno("退出确认", "确定要离开咸师反诈迷雾吗？"):
            self.root.destroy()

    def clear_all_widgets(self):
        for w in self.root.winfo_children():
            if isinstance(w, (tk.Label, tk.Scale)):
                w.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    # 隐藏控制台图标（可选）
    # root.iconbitmap('your_icon.ico')
    game = AntiFraudGame(root)
    root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))
    root.mainloop()
