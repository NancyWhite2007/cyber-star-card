import unittest, sqlite3
import exploration as e
import core as k
import cloud_config as cloud
from streamlit.testing.v1 import AppTest

class Exploration(unittest.TestCase):
    def test_original_deck_and_owned_actions(self):
        db=sqlite3.connect(":memory:")
        token=cloud.session.set((db,{}))
        try:
            k.init(False)
            self.assertEqual(set(sum([cards for _,cards in e.FAMILIES.values()],[])),set(k.deck))
            self.assertEqual(len(e.ACTIONS),24)
            self.assertEqual(e.daily(k.deck,"luna","2026-12-25"),e.daily(k.deck,"luna","2026-12-25"))
            deck=e.shuffled(k.deck)
            self.assertEqual(len(set(deck)),24)
            x=k.draw("luna","职业","合成示例",deck[:3],"学业与职业选择")
            self.assertEqual(x["cards"],deck[:3])
            with self.assertRaises(ValueError):k.draw("luna","职业","",[deck[0]]*3)
            body=k.generate("luna",x)
            self.assertEqual(k.parse_report(body)["positions"],list(e.SPREADS["学业与职业选择"]))
            k.save("luna",x["id"],body)
            k.set_action("luna",x["id"])
            k.set_action("luna",x["id"])
            self.assertEqual(len(k.actions("luna")),1)
            self.assertFalse(k.actions("nova"))
            with self.assertRaises(ValueError):k.review_action("nova",x["id"],e.REVIEWS[0])
            k.review_action("luna",x["id"],e.REVIEWS[0])
            self.assertEqual(k.actions("luna")[0]["review"],e.REVIEWS[0])
            k.save_mood("luna","平静");k.save_mood("luna","开心")
            self.assertEqual(len(k.moods("luna")),1)
            self.assertFalse(k.moods("nova"))
            k.delete("luna",x["id"]);self.assertFalse(k.actions("luna"))
            c=k.room("luna")
            k.chat("luna",c,"示例","理性分析")
            self.assertIn("事实",k.history("luna",c)[0]["reply"])
        finally:
            cloud.session.reset(token);db.close()

    def test_user_ui_manual_and_review(self):
        a=AppTest.from_file("app.py",default_timeout=30).run()
        def click(label):
            next(x for x in a.button if x.label==label).click().run()
            self.assertFalse(a.exception,str(a.exception))
            a._run()
            self.assertFalse(a.exception,str(a.exception))
        click("进入天机阁")
        click("记录今日心情")
        click("开始探索")
        initial=a.session_state["shuffle"].copy()
        for label in ["✧ 1","✧ 8","✧ 24"]:click(label)
        click("揭晓已选星牌")
        self.assertEqual(a.session_state["draw"]["cards"],[initial[0],initial[7],initial[23]])
        click("生成解读 / 同牌重试")
        click("保存到个人中心")
        click("加入我的行动计划")
        click("个人中心")
        click("保存复盘")
        self.assertEqual(a.session_state["_db"].execute("select review from action_log").fetchone()[0],e.REVIEWS[2])
