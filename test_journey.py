"""V3 journey acceptance: service permissions and end-to-end UI."""
import unittest
import sqlite3
import cloud_config as cloud
import core as k
from streamlit.testing.v1 import AppTest

class Journey(unittest.TestCase):
    def test_timeline_and_backlog(self):
        db=sqlite3.connect(":memory:")
        token=cloud.session.set((db,{}))
        try:
            k.init()
            c=k.room("luna")
            t=k.apply("luna",c,"学业","复习计划",True)
            self.assertEqual(t,11)
            self.assertEqual(k.tickets("luna")[0]["w"],"B")
            self.assertEqual(k.tickets("luna")[0]["c"],c)
            self.assertEqual([x["action"] for x in k.timeline("luna",t)],["申请","派单"])
            self.assertNotIn("reason",k.timeline("luna",t)[0].keys())
            self.assertIn("自动",k.timeline("B",t)[-1]["reason"])
            for wrong in ("nova","A"):
                with self.assertRaises(ValueError): k.timeline(wrong,t)
            k.change("B",t,"accept")
            k.change("B",t,"process","反馈")
            k.change("B",t,"finish")
            k.change("luna",t,"rate",5,"回复对下一步有帮助")
            self.assertEqual(k.stats("ops")[0]["评价覆盖率"],1)
            self.assertEqual(k.tickets("luna")[0]["note"],"回复对下一步有帮助")
            self.assertEqual(k.timeline("luna",t)[-1]["action"],"rate")
            family=k.apply("luna",c,"家庭","示例",True)
            self.assertEqual(next(x for x in k.backlog("ops") if x["state"]=="pending")["n"],1)
            self.assertTrue(any(row["缺口"] for row in k.gaps("ops")))
            k.extra("admin","D",["家庭"])
            k.configure("admin","D","家庭",True)
            k.retry("ops")
            self.assertEqual(k.tickets("luna")[0]["w"],"D")
            self.assertEqual(k.tickets("luna")[0]["id"],family)
        finally:
            cloud.session.reset(token)
            db.close()

    def test_followup_and_topic_hint(self):
        db=sqlite3.connect(":memory:")
        token=cloud.session.set((db,{}))
        try:
            k.init()
            drawn=k.draw("luna","学业","如何规划复习？")
            body=k.generate("luna",drawn)
            k.save("luna",drawn["id"],body)
            room=k.room("luna",drawn["id"],"希望制定一份复习计划")
            context=k.service_context("luna",room)
            self.assertEqual(context["suggested"],"学业")
            self.assertTrue(k.consistency_notes("学业","家庭","希望制定一份复习计划"))
            ticket=k.apply("luna",room,"学业","希望制定一份复习计划",True)
            k.change("B",ticket,"accept")
            k.change("B",ticket,"process","先列清单")
            k.change("luna",ticket,"followup","还想确认下一步先做什么")
            with self.assertRaises(ValueError):
                k.change("B",ticket,"finish")
            k.change("B",ticket,"answer","先完成最小任务")
            k.change("B",ticket,"finish")
            row=next(item for item in k.tickets("luna") if item["id"]==ticket)
            self.assertEqual(row["followup_reply"],"先完成最小任务")
            self.assertEqual(k.stats("ops")[0]["种子工单"],10)
            self.assertEqual(k.stats("ops")[0]["业务工单"],1)
        finally:
            cloud.session.reset(token)
            db.close()

    def test_ui_journey(self):
        a=AppTest.from_file("app.py",default_timeout=30).run()
        def click(label):
            next(x for x in a.button if x.label==label).click().run()
            self.assertFalse(a.exception, str(a.exception))
            # AppTest may retain stale deltas across st.rerun; redraw without stale widget payloads.
            a._run()
            self.assertFalse(a.exception, str(a.exception))
        def choose(label,value):
            next(x for x in a.selectbox if x.label==label).select(value).run()
            self.assertFalse(a.exception,str(a.exception))
        self.assertEqual(a.selectbox[0].options, [k.display_name(x) for x in k.DEMO_ACCOUNTS])
        click("进入天机阁")
        click("开始探索")
        click("抽取三张星牌")
        self.assertEqual(len(set(a.session_state["draw"]["cards"])),3)
        click("生成解读 / 同牌重试")
        click("保存到个人中心")
        click("同意共享并进入树洞")
        c=a.session_state["cid"]
        click("发送")
        choose("选择演示案例","最近和朋友沟通不顺利")
        click("发送")
        replies=a.session_state["_db"].execute("select reply from messages where c=? order by id",(c,)).fetchall()
        self.assertEqual(len(replies),2)
        self.assertIn("备考",replies[0][0])
        self.assertIn("沟通不顺利",replies[1][0])
        next(x for x in a.checkbox if "单独授权" in x.label).check()
        click("确认申请")
        self.assertEqual(a.session_state["tid"],11)
        self.assertEqual(a.session_state["_db"].execute("select w from tickets where id=11").fetchone()[0],"B")
        choose("演示角色交接","B")
        click("切换角色并保留当前工单")
        self.assertEqual(a.session_state["tid"],11)
        click("接单")
        click("记录处理")
        click("完成服务")
        choose("演示角色交接","luna")
        click("切换角色并保留当前工单")
        self.assertEqual(a.session_state["cid"],c)
        click("提交评价")
        self.assertFalse(any(x.label=="提交评价" for x in a.button))
        click("用户首页")
        click("直接开启独立树洞")
        self.assertNotEqual(a.session_state["cid"],c)
        self.assertIsNone(a.session_state["tid"])
        click("用户首页")
        self.assertFalse(any(x.label=="查看当前工单" for x in a.button))
        click("星牌探索")
        click("抽取三张星牌")
        self.assertIsNone(a.session_state["cid"])
        self.assertIsNone(a.session_state["tid"])

if __name__=="__main__": unittest.main()
