# 第二关：消失的辅导员 - 多轮对话+限时决策+视觉反馈
import time
import threading


class FuDaoYuanLevel:
    def __init__(self):
        self.step = 0
        self.decision_time = 5  # 限时5秒
        self.timer = None
        self.timeout_flag = False

    def show_visual_effect(self, effect_type):
        """视觉反馈：模拟屏幕闪烁/震动"""
        if effect_type == "flash":
            print("\n⚠️ [屏幕闪烁] 转账截图突然弹出！⚠️")
        elif effect_type == "shake":
            print("\n📱 [窗口震动] 导员连续发来5条消息！📱")

    def play(self):
        print("\n========== 第二关：消失的辅导员 ==========")
        print("下午三点，你正在宿舍看书...")
        time.sleep(1)

        # 第一轮：导员突然私信
        print("\n[微信] 辅导员李老师：小咸，在吗？")
        time.sleep(1)
        print("[微信] 辅导员李老师：我在校外开会，急需给老教授转3000元手术费...")
        print("[微信] 辅导员李老师：但我银行卡限额了，想先转给你，你帮我转一下？")

        choice1 = input("\n你的选择：1. 答应帮忙  2. 有点可疑，先问问细节\n请选择(1/2): ")

        if choice1 == "2":
            print("\n[你] 李老师，您不是在学院办公室吗？怎么突然去校外了？")
            print("[辅导员] 临时会议，老教授心梗住院了，急需用钱！")
            # 进入第二轮压迫
            self.step = 1
        else:
            print("\n[你] 好的老师，您先转给我，我马上转给教授。")
            self.step = 2

        # 第二轮：转账截图+限时催促
        if self.step == 1:
            print("\n[辅导员] 我已经转给你3000元了，你看下截图。")
            self.show_visual_effect("flash")
            print("[截图显示] 转账3000元给 小咸，预计2小时内到账")
            print("[辅导员] 老教授等着做术前签字，你快先垫付转过去！")
            self.show_visual_effect("shake")

            # 限时决策（模拟压力）
            print(f"\n⏰ 你有 {self.decision_time} 秒时间决定... ⏰")

            def timeout_decision():
                time.sleep(self.decision_time)
                if not hasattr(self, 'decision_made'):
                    self.timeout_flag = True
                    print("\n⏰ 时间到！辅导员又发来消息：小咸，你到底转不转？教授等不及了！")

            timer_thread = threading.Thread(target=timeout_decision)
            timer_thread.start()

            choice2 = input("\n现在怎么办？1. 查看银行流水再决定  2. 马上转账救人  3. 打电话给导员确认\n请选择(1/2/3): ")
            self.decision_made = True

            if choice2 == "1":
                print("\n[你] 老师稍等，我查一下银行卡余额...")
                print("[银行APP] 当前余额：1200元，未收到3000元到账。")
                print("[你] 老师，钱还没到账啊？")
                print("[辅导员] 跨行转账有延迟！你先用自己的钱垫上，等到了你再取出来！")
                # 进入第三轮
                self.step = 3
            elif choice2 == "3":
                print("\n[你] 好的老师，我马上打电话给您确认一下。")
                print("[你] 拨通辅导员电话...")
                print("[真正的辅导员] 什么？转账？我从来没让你转过钱啊！这是诈骗！")
                print("\n🎉 恭喜！你识破了骗局！获得成就【反诈先锋】🎉")
                return True
            else:
                print("\n[你] 好的老师，我马上转！")
                print("[你] 向指定账户转账3000元...")
                print("\n💀 糟糕！转账后辅导员消失了，电话也打不通！💀")
                print("你被骗了3000元... 游戏结束")
                return False

        # 第三轮：道德勒索
        if self.step == 3:
            print("\n[辅导员] 小咸，我对你怎么样？奖学金评选我还在帮你争取呢。")
            print("[辅导员] 这点忙都不帮？你是不想在学院混了吗？")
            print("[辅导员] 再说了，我又不是不还你，钱到账了你取出来就行。")

            choice3 = input(
                "\n最终选择：1. 坚持等钱到账再转  2. 被说服，先垫付  3. 直接去学院办公室找辅导员\n请选择(1/2/3): ")

            if choice3 == "1" or choice3 == "3":
                print("\n[你] 老师，我还是觉得不太对，我去学院问问吧。")
                print("[你] 来到学院办公室，发现辅导员正在正常办公！")
                print("[真正的辅导员] 这是典型的冒充领导诈骗，幸好你没转账！")
                print("\n🎉 完美通关！获得【冷静分析】成就 🎉")
                return True
            else:
                print("\n[你] 好吧老师，我相信您...")
                print("[你] 向指定账户转账3000元...")
                print("\n💀 转账后，辅导员微信把你拉黑了！💀")
                print("你被骗了3000元... 游戏结束")
                return False

        return True


# 运行第二关
if __name__ == "__main__":
    level = FuDaoYuanLevel()
    level.play()