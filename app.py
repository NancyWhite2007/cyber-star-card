import streamlit as st
import sqlite3
import cloud_config
from streamlit.errors import StreamlitSecretNotFoundError
st.set_page_config("赛博天机阁 · 赛博星牌", "✧", layout="wide")
try:
    settings=st.secrets.get("demo",{})
except StreamlitSecretNotFoundError:
    settings={}
if "_db" not in st.session_state:
    st.session_state["_db"]=sqlite3.connect(":memory:",check_same_thread=False)
private=cloud_config.configure(settings,st.session_state["_db"])
import panels, base64, datetime as dt
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import core as k

st.warning(("受限演示配置 · 请确认平台已限制访问" if private else "公开演示配置 · 固定示例 · 离线")+" ｜ 仅限虚构内容，禁止真实密码或个人信息。每个连接独立，刷新或云端重启可能清空数据。")
st.markdown(
    """<style>
.stApp{background: radial-gradient(ellipse at 80% 0%,#142e5f,transparent 55%),#080d20}
.block-container{max-width:1120px;padding-top:4rem}
.star{background:radial-gradient(circle at center,#123967,#101632);border:1px solid #366992;border-radius:18px;text-align:center;padding:24px 4px;color:#99e9ef;letter-spacing:2px}
.star b{font-size:50px;display:block;margin:18px;color:#ccbaff}
h1{letter-spacing:3px} [data-testid=stMetric]{background:#171e3b;border-radius:14px;padding:15px}
</style>""",
    unsafe_allow_html=True,
)
k.init()
S = st.session_state


def go(page, **kw):
    S.update(page=page, **kw)
    st.rerun()


def show_report(body):
    obj = k.parse_report(body)
    if not obj:
        st.caption("旧版报告 · 分享前请核对正文节选")
        st.text(body)
        return
    st.caption(obj["mode"] + " · 仅供反思")
    for field, label in k.fields.items():
        st.markdown("**" + label + "**")
        st.text(obj[field])


def bridge(i, body):
    s = st.selectbox("摘要预览",[k.preview(body),"我想梳理学习计划"],key="preview"+i) if not private else st.text_area(
        "树洞摘要预览 · 可修改，仅本次会话使用",
        k.preview(body),
        max_chars=300,
        key="ai" + i,
    )
    if st.button("同意共享并进入树洞", key="yes" + i):
        go("情绪树洞", cid=k.room(a, i, s), tid=None, journey_report=i)
    if st.button("拒绝共享，独立对话", key="no" + i):
        go("情绪树洞", cid=k.room(a, i), tid=None, journey_report=i)


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC") if ts is not None else "—"


def independent():
    S.pop("draw", None)
    S.pop("body", None)
    go("情绪树洞", cid=k.room(a), tid=None, journey_report=None)


def progress():
    x = S.get("draw")
    reports = {r["id"]:r for r in k.reports(a)}
    rid = S.get("journey_report")
    if rid is None and x:
        rid = x["id"]
    room = next((r for r in k.rooms(a) if r["id"] == S.get("cid")),None)
    t = next((t for t in k.tickets(a) if t["id"] == S.get("tid") and room and t["c"] == room["id"]),None)
    labels = ["需求识别", "智能解读", "自愿协同", "人工履约", "用户评价"]
    step = (5 if t and t["state"] == "done" and t["score"] else 4 if t and t["state"] == "done" else 3 if t else 2 if room
            else 1 if rid in reports or (x and S.get("body")) else 0)
    for j, col in enumerate(st.columns(5)):
        skipped = room and rid is None and j < 2
        status = "跳过" if skipped else "已取消" if t and t["state"]=="cancelled" and j==3 else "✓ 完成" if j < step else "当前" if j == step else "待选"
        col.caption(status + " · " + labels[j])
    return x, rid, reports, room, t


def home():
    st.write("从一次提问到一次反馈，让每一步自主可选。")
    x, rid, reports, room, t = progress()
    if t:
        st.info(f"当前工单 #{t['id']} · {states[t['state']]} · {t['w'] or '等待匹配'}")
        if st.button("查看当前工单",type="primary"):
            go("我的工单")
        if t["state"] in ("done","cancelled") and room and not room["closed"]:
            if st.button("返回会话，发起新申请"):
                go("情绪树洞")
    elif room:
        st.info(f"当前树洞 #{room['id']} · {'已结束' if room['closed'] else '可继续'}")
        if st.button("继续当前会话",type="primary"):
            go("情绪树洞")
    elif rid in reports or x:
        st.info("当前探索 · " + (reports[rid]["topic"] if rid in reports else x["topic"]))
        if st.button("继续探索" if x and x["id"]==rid else "查看选中报告",type="primary"):
            go("星牌探索" if x and x["id"]==rid else "个人中心")
    elif st.button("开始探索", type="primary"):
        go("星牌探索")
    if st.button("直接开启独立树洞"):
        independent()
    st.divider()
    for col,(label, count) in zip(st.columns(3),[("已存报告",len(reports)),("树洞会话",len(k.rooms(a))),("人工工单",len(k.tickets(a)))]):
        col.metric(label,count)


def explore():
    topic = st.selectbox("探索主题", k.topics)
    q = st.text_input("想梳理的问题（选填）", max_chars=300) if private else st.selectbox("示例问题",["如何规划复习？","怎样分配时间？",""])
    if st.button("重新抽取" if "draw" in S else "抽取三张星牌", type="primary"):
        x=k.draw(a, topic, q)
        go("星牌探索", draw=x, body=None, cid=None, tid=None, journey_report=x["id"])
    if "draw" not in S:
        st.caption("从 24 张星牌中不重复抽取。每张牌提供一个观察角度。")
    x = S.get("draw")
    if x:
        st.text("本轮 · " + x["topic"] + "  " + x["q"])
    for col, l, c, g in zip(
        st.columns(3), k.labels, x["cards"] if x else ["待揭晓"] * 3, "☾✧☼"
    ):
        col.markdown(
            f'<div class="star">{l}<b>{g}</b><h3>{c}</h3>{k.deck.get(c,"✦")}</div>',
            unsafe_allow_html=True,
        )
    if not x:
        return
    if not S.body:
        if st.button("生成解读 / 同牌重试"):
            try:
                S.body = k.generate(a, x)
            except ValueError:
                st.error("生成失败，请用原牌重试")
                return
            st.rerun()
        return
    show_report(S.body)
    if st.button("保存到个人中心"):
        k.save(a, x["id"], S.body)
        st.success("已保存")
    if st.button("结束本轮，返回首页"):
        S.pop("draw",None); S.pop("body",None)
        go("用户首页", cid=None, tid=None, journey_report=None)
    bridge(x["id"], S.body)


def archive():
    date = st.text_input("按 UTC 日期查找，例如 2026-12，也可留空") if private else ""
    rows = k.reports(a, date)
    st.caption(
        f"找到 {len(rows)} 份报告。删除会清除关联 AI 上下文，人工授权需在我的工单另行撤回。"
    )
    for r in rows:
        i = r["id"]
        with st.expander(r["day"] + " · " + r["topic"] + " · " + r["cards"]):
            if st.button("设为当前旅程",key="select"+i):
                S.pop("draw",None); S.pop("body",None)
                go("用户首页",journey_report=i,cid=None,tid=None)
            show_report(r["body"])
            bridge(i, r["body"])
            if st.button("确认删除报告", key="del" + i):
                k.delete(a, i)
                if S.get("draw", {}).get("id") == i:
                    S.pop("draw")
                    S.pop("body")
                if S.get("journey_report")==i:
                    S.journey_report=None
                st.rerun()


def chat():
    if st.button("新建独立会话"):
        independent()
    data = {r["id"]: r for r in k.rooms(a)}
    if not data:
        return
    current = S.get("cid")
    c = st.selectbox("切换会话", list(data),
        index=list(data).index(current) if current in data else 0,
        format_func=lambda i: f"星夜 #{i}" + (" · 已结束" if data[i]["closed"] else ""),
        key=f"room_choice_{current}")
    if c != current:
        S.pop("draw", None); S.pop("body", None)
        linked = [t for t in k.tickets(a) if t["c"] == c]
        go("情绪树洞", cid=c, tid=linked[0]["id"] if linked else None, journey_report=data[c]["r"])
    r = data[c]
    if r["closed"]:
        st.info("会话已结束")
        return
    st.caption(
        "赛博小道士 · AI 陪伴。撤回或结束将清空本地本轮聊天及摘要，无法删除供应商历史。人工授权独立管理。"
    )
    if r["revoked"]:
        st.caption("AI 摘要已撤回；可继续独立对话。")
    elif not r["summary"]:
        st.caption("独立对话 · 未共享报告摘要。")
    if r["summary"]:
        st.text("已授权 AI · " + r["summary"])
        if st.button("撤回 AI 授权"):
            k.end(a, c)
            st.rerun()
    for q, b in k.history(a, c):
        st.chat_message("user").text(q)
        st.chat_message("assistant").text(b)
    with st.form("talk" + str(c), clear_on_submit=True):
        q = st.text_input("这一刻你想聊什么？", max_chars=500) if private else st.selectbox("模拟对话",["我在准备考试","想安排一周计划"])
        if st.form_submit_button("发送") and q:
            k.chat(a, c, q)
            st.rerun()
    st.subheader("人工服务")
    active = next((t for t in k.tickets(a) if t["c"]==c and t["state"] not in ("done","cancelled")),None)
    if active:
        st.info(f"在办工单 #{active['id']} · {states[active['state']]}")
        if st.button("查看在办工单"):
            go("我的工单",tid=active["id"])
    else:
        st.caption("本会话暂无在办工单，可发起申请。")
    st.caption(
        "按在线排班受理，无固定值守时间。同会话仅限一张在办单，结束后可再次申请，无法保证即时回复。"
    )
    if not active:
        with st.form(f"human{c}", clear_on_submit=True):
            cat = st.selectbox("类别", k.cats)
            s = st.text_area("仅向本单负责人提供以下文字", max_chars=300) if private else st.selectbox("授权摘要",["希望制定一份复习计划","想安排休息时间"])
            ok = st.checkbox("我单独授权人工服务读取上述摘要")
            if st.form_submit_button("确认申请"):
                if not ok or not s.strip():
                    st.warning("请填写摘要并确认独立授权")
                else:
                    tid=k.apply(a, c, cat, s, ok)
                    go("我的工单",tid=tid)
    if st.button("结束并清空会话"):
        k.end(a, c, True)
        st.rerun()


states = dict(
    pending="待分配",
    assigned="待接单",
    accepted="已接单",
    processing="处理中",
    done="已完成",
    cancelled="已取消",
)


def orders():
    if role in ("ops", "admin") and st.button("批量重试待分配"):
        k.retry(a)
        st.rerun()
    if st.button("刷新工单"):
        st.rerun()
    rows = k.tickets(a)
    if not rows:
        st.info("暂无工单")
    active_states = ("pending","assigned","accepted","processing")
    if role == "staff":
        for col,(label,sts) in zip(st.columns(3), [("待接单",("assigned",)),("跟进中",("accepted","processing")),("已完成",("done",))]):
            col.metric(label,sum(x["state"] in sts for x in rows))
    if rows:
        ordered = sorted(rows, key=lambda x:(x["state"] not in active_states,x["ts"] if x["state"] in active_states else -x["ts"],x["id"]))
        items = {x["id"]:x for x in ordered}
        selected = S.get("tid")
        idx = list(items).index(selected) if selected in items else 0
        chosen = st.selectbox("定位工单",list(items),index=idx,key=f"ticket_choice_{selected}",
            format_func=lambda i:f"#{i} · {items[i]['cat']} · {states[items[i]['state']]} · {items[i]['w'] or '未分配'}")
        if chosen != selected:
            if role=="user":
                room = next(r for r in k.rooms(a) if r["id"]==items[chosen]["c"])
                if S.get("cid") != room["id"]:
                    S.pop("draw",None); S.pop("body",None)
                    S.update(cid=room["id"],journey_report=room["r"])
            S.tid=chosen
            st.rerun()
        rows=[items[chosen]]
    for x in rows:
        i = x["id"]
        s = x["state"]

        def act(label, action, v=None):
            if st.button(label, key=action + str(i)):
                k.change(a, i, action, v)
                st.rerun()

        with st.container(border=True):
            st.subheader(f"#{i} · {x['cat']} · {states[s]} · {x['w'] or '排队中'}")
            st.caption(f"申请 {utc(x['ts'])} ｜ 首次接单 {utc(x['accepted'])} ｜ 完成 {utc(x['done'])}")
            with st.expander("流转时间线", expanded=True):
                events=k.timeline(a,i)
                if not events:
                    st.caption("历史合成样本，未记录派单快照；不以当前负荷反推。")
                for e in events:
                    st.text(f"{utc(e['ts'])} · {e['action']}"+(f" · {e['old'] or '未分配'} → {e['new']}" if e['new'] and e['new']!=e['old'] else ""))
                    if role!="user" and e["reason"]:
                        st.caption(e["reason"])
            if role in ("user", "staff"):
                st.text(x["summary"] or "授权已撤回")
                if x["reply"]:
                    st.text("工作人员回复 · " + x["reply"])
                if x["score"]:
                    st.text(f"评分 {x['score']} / 5")
            if role == "user":
                if s == "done" and not x["score"]:
                    act("提交评价", "rate", st.slider("评分", 1, 5, 4, key=f"s{i}"))
                if not x["revoked"]:
                    if s not in ("done","cancelled"):
                        act("取消申请", "cancel")
                    act("撤回人工授权并清除回复（未完成单将取消）", "revoke")
            elif role == "staff":
                if s == "assigned":
                    act("接单", "accept")
                if s == "accepted":
                    act(
                        "记录处理",
                        "process",
                        st.text_input("给用户的回复", key=f"r{i}", max_chars=500) if private else st.selectbox("示例反馈",["先列清单，再按期限排序","今天先完成最小任务"],key=f"r{i}"),
                    )
                if s == "processing":
                    act("完成服务", "finish")
            elif s not in ("done", "cancelled"):
                opts = [
                    p["name"]
                    for p in k.roster(a)
                    if p["online"]
                    and x["cat"] in p["skills"].split(",")
                    and p["name"] != x["w"]
                ]
                if s == "pending" and st.button("重新匹配", key=f"p{i}"):
                    k.dispatch(a, i)
                    st.rerun()
                if opts:
                    w = st.selectbox("指定在线人员", opts, key=f"w{i}")
                    if st.button("派单或转派", key=f"d{i}"):
                        k.dispatch(a, i, w)
                        st.rerun()
    if role in ("ops", "admin"):
        st.subheader("流转日志")
        st.dataframe([dict(r) for r in k.logs(a)])


def dashboard():
    st.subheader("实时调度 · 优先关注等待")
    waiting={r["state"]:r for r in k.backlog(a)}
    for col,state,label in zip(st.columns(2),("pending","assigned"),("待分配","待接单")):
        row=waiting.get(state,{})
        col.metric(label,row.get("n",0),help="当前全部在办工单，不受滚动窗口限制")
        col.caption(f"最久自申请起等待 {row.get('oldest',0):.1f} 分钟" if row else "暂无等待")
    one,two,three=st.columns(3)
    if one.button("前往工单调度"): go("工单调度",tid=None)
    if two.button("重试待分配"): k.retry(a); st.rerun()
    if three.button("查看运营分析"): go("运营分析")
    days = st.radio("滚动窗口（天）", [7, 30, 90], horizontal=True)
    st.button("刷新数据")
    st.caption(
        "按各对象创建时间入组，统计截至当前的结果。进入率按去重报告，转人工率按有单会话，完成率按全部申请（含取消）。等待取首次接单减申请，满意度按有效评分。"
    )
    metrics, topics, trend = k.stats(a, days)
    for n, (label, v) in enumerate(metrics.items()):
        if n % 4 == 0:
            cols = st.columns(4)
        cols[n % 4].metric(
            label,
            (
                "暂无数据"
                if v is None
                else f"{v:.1%}" if "率" in label else str(round(v, 2))
            ),
        )
    for col, data, label in zip(st.columns(2), [topics, trend], ["主题", "生成日 UTC"]):
        if data:
            col.plotly_chart(
                px.bar(
                    pd.DataFrame(data, columns=[label, "报告数"]),
                    x=label,
                    y="报告数",
                    color_discrete_sequence=["#80dfeb"],
                ),
                use_container_width=True,
            )
    st.subheader("实时负荷 · 全部未完成且未取消")
    staff = [dict(x) for x in k.roster(a)]
    st.dataframe(
        pd.DataFrame(staff).rename(
            columns=dict(
                name="人员", cat="类别", online="在线", last="最近分配秒戳", n="负荷"
            )
        )
    )
    if role == "admin":
        if private:
            with st.expander("新增服务人员"):
                with st.form("create_staff", clear_on_submit=True):
                    name = st.text_input("人员账号")
                    password = st.text_input("独立密码", type="password")
                    confirm = st.text_input("确认人员密码", type="password")
                    category = st.selectbox("初始服务类别", k.cats)
                    st.caption(
                        "账号 3–24 位，密码 8–128 位且含英文字母和数字。新人员默认离线。"
                    )
                    if st.form_submit_button("创建人员"):
                        k.add_staff(a, name, password, confirm, category)
                        S.newstaff = name
                        st.rerun()
        if S.get("newstaff"):
            st.success("已创建人员 " + S.newstaff)
        names = [x["name"] for x in staff]
        w = st.selectbox(
            "排班人员",
            names,
            index=names.index(S.newstaff) if S.get("newstaff") in names else 0,
        )

        if S.get("notice"):
            st.success(S.pop("notice"))
        row = next(x for x in staff if x["name"] == w)
        cat = st.selectbox("服务类别", k.cats, k.cats.index(row["cat"]), key="cfg" + w)
        extra = st.multiselect(
            "附加类别",
            k.cats,
            [v for v in row["skills"].split(",") if v != row["cat"]],
            key="extra" + w,
        )
        on = st.checkbox("在线", bool(row["online"]), key="on" + w)
        if st.button("更新排班"):
            k.configure(a, w, cat, on)
            k.extra(a, w, extra)
            S.notice = f"{w} · {cat} · " + ("在线" if on else "离线")
            st.rerun()


st.caption(
    "✦  赛 博 天 机 阁    /    CYBER STAR CARD    ·    "
    + ("在线模型 · 内容会发送给配置的供应商" if k.is_online() else "离线模拟 · 不调用模型")
)
st.caption(
    "仅供成年人娱乐与自我反思，解读存在不确定性，不提供预测或心理诊疗。仅用合成数据。"
)
try:
    if "a" not in S:
        art = base64.b64encode(Path(__file__).with_name("orb.svg").read_bytes()).decode()
        st.markdown(
            f'<div style="padding:5% 4%;border:1px solid #344771;border-radius:22px;background:#09162e url(data:image/svg+xml;base64,{art}) right center/contain no-repeat"><small>TIANJI　/　01</small><h1>赛博星牌</h1>探索　·　陪伴　·　协作</div>',
            unsafe_allow_html=True,
        )
        st.write("从三张牌开始，给自己一个整理思绪的夜晚。")
        with st.form("login"):
            name = st.text_input("账号") if private else st.selectbox("演示账号",["luna","nova","B","A","C","D","E","ops","admin"])
            pw = st.text_input("密码", type="password") if private else "Star!2026"
            if st.form_submit_button("进入天机阁"):
                S.role = k.login(name, pw)
                S.a = name
                st.rerun()
        st.caption("演示账号 luna / 服务 B / 运营 ops / 管理 admin　密码 Star!2026")
        if private:
            with st.expander("注册普通用户"):
                with st.form("signup", clear_on_submit=True):
                    st.caption(
                        "账号 3–24 位中文、英文、数字或下划线。密码 8–128 位，包含英文字母和数字。请使用合成密码。"
                    )
                    new = st.text_input("注册账号")
                    password = st.text_input("注册密码", type="password")
                    confirm = st.text_input("确认密码", type="password")
                    if st.form_submit_button("提交注册"):
                        k.register(new, password, confirm)
                        st.success("注册成功，请使用新账号登录")
        st.stop()
    a, role = S.a, S.role
    nav = (
        {
            "用户首页": home,
            "星牌探索": explore,
            "个人中心": archive,
            "情绪树洞": chat,
            "我的工单": orders,
        }
        if role == "user"
        else (
            {"服务工作台": orders}
            if role == "staff"
            else {
                "经营看板": dashboard,
                "工单调度": orders,
                "运营分析": lambda: panels.filter_view(a),
                "财务决策": lambda: panels.finance(a),
            }
        )
    )
    st.sidebar.title("✧ 赛博星牌")
    st.sidebar.text(a + " · " + {"user":"用户","staff":"服务人员","ops":"运营","admin":"管理员"}[role])
    page = S.get("page", next(iter(nav)))
    for p in nav:
        if st.sidebar.button(
            p, use_container_width=True, type="primary" if page == p else "secondary"
        ):
            go(p)
    if not private:
        # Explicit same-tab hand-off, no previous identity's widget state retained.
        target_options=["luna","nova","A","B","C","D","E","ops","admin"]
        target=st.sidebar.selectbox("演示角色交接",[n for n in target_options if n!=a])
        if st.sidebar.button("切换角色并保留当前工单"):
            db=S["_db"]; tid=S.get("tid")
            newrole=k.login(target,"Star!2026")
            allowed={t["id"]:t for t in k.tickets(target)}
            S.clear(); S.update(_db=db,a=target,role=newrole)
            if tid in allowed:
                S.tid=tid
                S.page="我的工单" if newrole=="user" else "服务工作台" if newrole=="staff" else "工单调度"
                if newrole=="user":
                    S.cid=allowed[tid]["c"]
                    room=next(r for r in k.rooms(target) if r["id"]==S.cid)
                    S.journey_report=room["r"]
            st.rerun()
    if st.sidebar.button("退出登录"):
        db=S["_db"]
        S.clear()
        S["_db"]=db
        st.rerun()
    page = S.get("page", next(iter(nav)))
    st.title(page)
    nav[page]()
except ValueError as e:
    st.warning(str(e))

