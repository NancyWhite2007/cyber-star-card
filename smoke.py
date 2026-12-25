from streamlit.testing.v1 import AppTest
from unittest.mock import patch
import sqlite3
def app(settings):
 a=AppTest.from_file("app.py",default_timeout=30)
 a.secrets["demo"]=settings
 a.run()
 assert not a.exception
 return a
def click(a,name):
 next(b for b in a.button if b.label==name).click().run()
 assert not a.exception
 # AppTest can retain stale widget deltas after st.rerun and identity switches.
 a._run()
 assert not a.exception
fake=dict(online=True,api_key="mock-only",base_url="https://example.invalid/v1",model="fixture")
with patch("requests.post") as post:
 a=app(dict(fake,mode="public"))
 assert not a.text_input
 click(a,"进入天机阁")
 click(a,"开始探索")
 click(a,"抽取三张星牌")
 click(a,"生成解读 / 同牌重试")
 click(a,"保存到个人中心")
 assert not post.called
 click(a,"退出登录")
 assert a.session_state["_db"].execute("select count(*) from reports").fetchone()[0]==1
 b=app(dict(fake,mode="private"))
 assert b.session_state["_db"].execute("select count(*) from reports").fetchone()[0]==0
 b.text_input[0].input("luna");b.text_input[1].input("Star!2026")
 click(b,"进入天机阁");click(b,"开始探索");click(b,"抽取三张星牌")
 import core,json
 post.return_value.json.return_value={"choices":[{"message":{"content":json.dumps(dict.fromkeys(core.fields,"模拟"))}}]}
 click(b,"生成解读 / 同牌重试")
 assert post.call_count==1 and post.call_args.kwargs["json"]["model"]=="fixture"
 assert post.call_args.kwargs["headers"]["Authorization"]=="Bearer "+fake["api_key"]
 assert "mock-only" not in str(b.caption)
 a.selectbox[0].select("admin").run()
 click(a,"进入天机阁")
 assert any(b.label=="工单调度" for b in a.button)
 print('PASS public guard, isolated sessions, private mock, logout, admin')

