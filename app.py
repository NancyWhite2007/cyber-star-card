import streamlit as st
import sqlite3, os
import cloud_config
from streamlit.errors import StreamlitSecretNotFoundError
st.set_page_config("赛博天机阁 · 赛博星牌", "✧", layout="wide")
try:
    settings=st.secrets.get("demo",{})
except StreamlitSecretNotFoundError:
    settings={}
collab = os.environ.get("STARCARD_COLLAB") == "1" or settings.get("collab") is True
if collab:
    import core as k
    k.DB = os.environ.get("STARCARD_DB", "collab.sqlite")
    private=cloud_config.configure(settings, None)
else:
    if "_db" not in st.session_state:
        st.session_state["_db"]=sqlite3.connect(":memory:",check_same_thread=False)
    private=cloud_config.configure(settings,st.session_state["_db"])
import panels, datetime as dt
from html import escape
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import core as k
import exploration as e

# Static styles and original CSS constellation illustration; no external assets or scripts.
st.markdown("<style>"+Path(__file__).with_name("visual.css").read_text()+"</style>",unsafe_allow_html=True)

def astral_art():
    # Original decorative CSS constellation instrument, reused across the brand.
    return """<div class="astral-scene" aria-hidden="true">
    <div class="astral-haze"></div><div class="astral-dial"></div><div class="astral-ring"></div>
    <div class="astral-cross"></div><div class="astral-lens"></div>
    <div class="astral-arc arc-one"></div><div class="astral-arc arc-two"></div>
    <span class="orbit-point point-one">✧</span><span class="orbit-point point-two">✦</span>
    <span class="orbit-point point-three">✧</span><span class="orbit-point point-four">✦</span>
    <div class="astral-card ac-left"><i>☽</i></div><div class="astral-card ac-right"><i>☼</i></div>
    <div class="astral-card ac-center"><i>✧</i></div></div>"""

def show_intro():
    st.markdown(f"""<div class="intro-shell"><input class="intro-toggle" type="checkbox" id="skip-stellar-intro" aria-label="跳过开场动画">
    <div class="celestial-intro" role="region" aria-label="赛博星牌开场动画">
      <div class="intro-starfield" aria-hidden="true"></div>
      <label class="skip-intro" for="skip-stellar-intro">跳过开场　→</label>
      <div class="intro-core" aria-hidden="true">
        {astral_art()}<div class="orbit-a"></div><div class="orbit-b"></div><div class="orbit-c"></div>
      </div>
      <div class="intro-name">赛博星牌</div>
      <div class="intro-sub">CYBER STAR CARD</div>
      <div class="intro-progress" aria-hidden="true"></div>
    </div></div>""",unsafe_allow_html=True)

# The five-second overlay is client-side, only on a fresh Streamlit session.
# A widget rerun, navigation or identity handoff must not replay it.
if "_intro_seen" not in st.session_state:
    st.session_state["_intro_seen"]=True
    if "a" not in st.session_state:
        show_intro()

mode = "本机协作 · 文件库" if collab else ("受限演示 · 请确认平台访问限制" if private else "公开演示 · 离线")
if k.is_online(): mode += " · 内容将发送给已配置供应商"
store_note = "本机文件库可在刷新后保留工单，不同浏览器可分别登录。通知只在本应用内显示。" if collab else "连接独立，刷新可能清空数据。"
st.markdown(f'<div class="modebar-note"><strong>{escape(mode)}</strong><span>仅用虚构内容，不输入真实密码或个人资料。{escape(store_note)}仅供成人娱乐与反思，非诊疗或预测。</span></div>',unsafe_allow_html=True)
k.init()
S = st.session_state


def go(page, **kw):
    S.update(page=page, **kw)
    st.rerun()


PAGE_INFO = {
    "用户首页": ("✧","今晚，给自己留一刻星光。探索、倾听、行动，再回来看看变化。"),
    "星牌探索": ("✵","选择主题与牌阵，亲手翻开三张星牌，找到属于此刻的思考角度。"),
    "个人中心": ("◇","星轨档案 · 回看星牌、心情与行动复盘。"),
    "情绪树洞": ("☽","在这里自由选择 AI 陪伴，或申请人工客服。"),
    "我的工单": ("◈","追踪服务进度、反馈与评价。"),
    "服务工作台": ("✦","查看分配给自己的任务，接单、记录反馈并完成服务。"),
    "经营看板": ("◉","掌握服务需求、实时等待、员工负荷与经营指标。"),
    "工单调度": ("⌁","追踪业务流转，及时匹配与转派工单。"),
    "运营分析": ("◫","按日期、类别与服务人员筛选，分析服务质量。"),
    "财务决策": ("◈","对照模拟台账，测算经营利润、定价与佣金方案。"),
}
NAV_ICONS = {"用户首页":":material/home:","星牌探索":":material/auto_awesome:","个人中心":":material/bookmarks:","情绪树洞":":material/forum:","我的工单":":material/confirmation_number:","服务工作台":":material/support_agent:","经营看板":":material/dashboard:","工单调度":":material/route:","运营分析":":material/monitoring:","财务决策":":material/calculate:"}
CARD_SYMBOLS = dict(zip(k.deck, "☽ ▲ ☼ ✦ ⟡ ◈ ≋ ◇ ◎ ◉ ✧ ▰ ⌁ ◍ ≈ ▣ ☀ ⟢ ✶ ☾ ❋ ⊙ ☂ ⟐".split()))

def page_header(page):
    icon,desc=PAGE_INFO[page]
    if page=="用户首页":
        st.markdown(f'<div class="pagehead homehead"><div class="homeart">{astral_art()}</div><h1>{escape(k.display_name(a))}，欢迎来到天机阁</h1><p>{escape(desc)}</p></div>',unsafe_allow_html=True)
    else:
        style="management" if role in ("ops","admin","staff") else ""
        st.markdown(f'<div class="pagehead {style}"><h1>{escape(page)}</h1><p>{escape(desc)}</p><span class="page-glyph" aria-hidden="true">{icon}</span></div>',unsafe_allow_html=True)

def show_report(body):
    obj = k.parse_report(body)
    if not obj:
        st.caption("旧版报告 · 分享前请核对正文节选")
        st.text(body)
        return
    st.caption(obj.get("mode","报告") + " · 仅供反思")
    def part(field, extra=""):
        return f'<div class="report-part {extra}"><strong>{escape(dict(zip(("current_state","potential_challenge","action_guidance"),obj.get("positions",k.labels))).get(field,k.fields[field]))}</strong><p>{escape(str(obj[field]))}</p></div>'
    st.markdown(part("summary","report-summary")+
        '<div class="report-grid">'+''.join(part(f) for f in ("current_state","potential_challenge","action_guidance"))+'</div>'+
        part("reflection_question","report-reflection"),unsafe_allow_html=True)


def bridge(i, body):
    st.markdown("#### 下一步 · 自愿协同")
    st.caption("仅共享下方选定摘要；拒绝共享也能继续对话。")
    s = st.selectbox("摘要预览",[k.preview(body),"我想梳理学习计划"],key="preview"+i) if not private else st.text_area(
        "树洞摘要预览 · 可修改，仅本次会话使用",
        k.preview(body),
        max_chars=300,
        key="ai" + i,
    )
    l,r=st.columns(2)
    if l.button("同意共享并进入树洞", key="yes" + i,type="primary",use_container_width=True):
        go("情绪树洞", cid=k.room(a, i, s), tid=None, journey_report=i)
    if r.button("拒绝共享，独立对话", key="no" + i,use_container_width=True):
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
            else 2 if rid in reports or (x and S.get("body")) else 1 if x else 0)
    parts=[]
    for j,label in enumerate(labels):
        skipped = room and rid is None and j < 2
        status = "跳过" if skipped else "已取消" if t and t["state"]=="cancelled" and j==3 else "✓ 完成" if j < step else "当前步骤" if j == step else "待选"
        cls = "skipped" if skipped else "cancelled" if status == "已取消" else "complete" if j < step else "active" if j==step else ""
        parts.append(f'<div class="jstep {cls}"><small>{escape(status)}</small><strong>{escape(label)}</strong></div>')
    st.markdown('<div class="journey">'+''.join(parts)+'</div>',unsafe_allow_html=True)
    return x, rid, reports, room, t


def home():
    card=e.daily(k.deck,a)
    st.caption("星象大厅 · DAILY CONSTELLATION · V3.15" + (" · 请选择合成示例，勿记录真实隐私" if not private else ""))
    left,right=st.columns([1,1.15],gap="large")
    with left:
        st.markdown(f'<div class="daily-star"><span>✦ 今日星牌 · {escape(e.family(card))}</span><div class="daily-symbol">{CARD_SYMBOLS[card]}</div><h2>{escape(card)}</h2><p>{escape(k.deck[card])}</p><small>{escape(e.ACTIONS[card])}</small></div>',unsafe_allow_html=True)
        st.caption("每日灵感按日期生成，仅作反思提示。")
    with right:
        st.markdown("### 此刻的心情")
        mood=st.radio("选择心情",e.MOODS,horizontal=True,key="mood_today")
        if st.button("记录今日心情",use_container_width=True):
            k.save_mood(a,mood);st.success("已记录，可前往星轨档案回顾")
        st.markdown("### 你想探索什么？")
        for col,topic in zip(st.columns(3),("学业","职业","人际关系")):
            if col.button(topic,use_container_width=True,key="theme"+topic):
                S.pop("draw",None);S.pop("body",None);S.pop("shuffle",None);S.pop("picked",None)
                go("星牌探索", explore_topic=topic,cid=None,tid=None,journey_report=None)
        for col,topic in zip(st.columns(3),("自我认知","情感探索","每日灵感")):
            if col.button(topic,use_container_width=True,key="theme"+topic):
                S.pop("draw",None);S.pop("body",None);S.pop("shuffle",None);S.pop("picked",None)
                go("星牌探索", explore_topic=topic,cid=None,tid=None,journey_report=None)
    with st.expander("继续我的服务旅程",expanded=True):
        x, rid, reports, room, t = progress()
        _home_actions(x,rid,reports,room,t)
    pending_review = [row for row in k.actions(a) if not row["review"]]
    if pending_review:
        st.info(f"有 {len(pending_review)} 条行动计划尚未复盘。完成后可回到星轨档案记下这次尝试的结果。")
        if st.button("去复盘行动计划"):
            go("个人中心")
    with st.expander("异常路径演示"):
        st.markdown(
            "主链之外，建议按这个顺序补看四步：\n"
            "1. 保存报告后进入树洞时拒绝共享摘要，确认独立对话仍可继续。\n"
            "2. 演示家庭排队前，先确认 D 仍离线且没有家庭技能。人工申请选择「家庭」，确认工单停在待分配，用户页写明已进入队列。默认在线人员已覆盖学业、职业、人际关系、自我认知、情感探索和每日灵感；家庭仍要先补技能并上线，再重试。\n"
            "3. 管理员给 Service Staff-D 增加家庭技能并上线，系统自动重试；运营也可手动重试。\n"
            "4. 用户取消未完成申请，确认授权摘要被清除。"
        )
    st.markdown("### 我的星轨")
    col1,col2,col3=st.columns(3)
    col1.metric("星牌报告",len(reports))
    col2.metric("心情记录",len(k.moods(a)))
    col3.metric("行动计划",len(k.actions(a)))
    if st.button("打开星轨档案",use_container_width=True):
        go("个人中心")
    
def _home_actions(x,rid,reports,room,t):
    if t:
        st.info(f"当前工单 #{t['id']} · {states[t['state']]} · {k.display_name(t['w']) or '等待匹配'}")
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
    else:
        left,right=st.columns(2)
        if left.button("开始探索",type="primary",use_container_width=True,icon=":material/auto_awesome:"):
            go("星牌探索")
        if right.button("直接开启独立树洞",use_container_width=True,icon=":material/forum:"):
            independent()
        return
    if st.button("直接开启独立树洞",icon=":material/forum:"):
        independent()


def explore():
    l,r=st.columns([1,2])
    preferred=S.get("explore_topic","学业")
    topic=l.selectbox("探索主题", k.topics,index=k.topics.index(preferred),key="topic_"+preferred)
    questions={"学业":["如何规划复习？","怎样分配时间？"],"职业":["如何梳理职业选择？","如何准备一次尝试？"],"人际关系":["如何改善沟通？","如何表达自己的需求？"],"自我认知":["如何认识自己的优势？","如何安排休息？"],"情感探索":["怎样梳理自己的感受？","如何表达边界？"],"每日灵感":["今天可以尝试什么？","如何安排今天？"]}
    q=r.text_input("想梳理的问题（选填）",max_chars=300) if private else r.selectbox("示例问题",questions[topic]+[""],key="question_"+topic)
    spreads=list(e.SPREADS)
    spread=st.selectbox("选择牌阵",spreads,index=spreads.index(e.TOPIC_SPREAD[topic]),key="spread_"+topic)
    st.caption(" · ".join(e.SPREADS[spread])+"｜牌面用于启发自我反思，不预测结果。")
    x=S.get("draw")
    cfg=(topic,q,spread)
    if S.get("shuffle_cfg")!=cfg:
        S.shuffle_cfg=cfg;S.shuffle=e.shuffled(k.deck);S.picked=[]
    if "shuffle" not in S:
        S.shuffle=e.shuffled(k.deck);S.picked=[]
    with st.expander("星牌仪式 · 亲手选择" if not x else "本轮已揭晓 · 重新选牌",expanded=not bool(x)):
        st.markdown("#### 星牌仪式 · 亲手选择")
        method=st.radio("抽牌方式",["亲手选牌","快速抽取"],horizontal=True)
        if method=="亲手选牌":
            st.caption(f"已选 {len(S.picked)}/3 张：牌背朝上，每次重新洗牌位置都会变化。")
            with st.container(key="deck_picker"):
                for row in range(4):
                    for col,idx in zip(st.columns(6),range(row*6,(row+1)*6)):
                        active=idx in S.picked
                        if col.button(("✓ " if active else "✧ ")+str(idx+1),key=f"pick_{idx}",use_container_width=True,disabled=active or len(S.picked)==3,help="选择一张未揭晓的星牌"):
                            S.picked=[*S.picked,idx];st.rerun()
            a1,a2=st.columns(2)
            if a1.button("重新洗牌",use_container_width=True):
                S.shuffle=e.shuffled(k.deck);S.picked=[];st.rerun()
            if a2.button("揭晓已选星牌",use_container_width=True,type="primary",disabled=len(S.picked)!=3):
                x=k.draw(a,topic,q,[S.shuffle[i] for i in S.picked],spread)
                S.shuffle=e.shuffled(k.deck);S.picked=[]
                go("星牌探索",draw=x,body=None,cid=None,tid=None,journey_report=x["id"])
    # Fast draw remains available for the classroom workflow.
    if st.button("抽取三张星牌",use_container_width=True,icon=":material/auto_awesome:"):
        x=k.draw(a,topic,q,spread=spread)
        S.shuffle=e.shuffled(k.deck);S.picked=[]
        go("星牌探索",draw=x,body=None,cid=None,tid=None,journey_report=x["id"])
    positions=e.SPREADS[x.get("spread","通用三牌阵")] if x else e.SPREADS[spread]
    if x:
        st.text("本轮 · "+x["topic"]+"  "+x["q"]+" · "+x.get("spread","通用三牌阵"))
    for j,(col,label,c) in enumerate(zip(st.columns(3),positions,x["cards"] if x else ["待揭晓"]*3)):
        symbol=CARD_SYMBOLS.get(c,"✦")
        accent=["#93e5ff","#c4aaff","#ffcef4"][j]
        meaning=(e.family(c)+" · "+k.deck[c]) if x else "抽牌后揭晓"
        col.markdown(f'<div class="star {"revealed" if x else "back"}" style="--cardaccent:{accent};--delay:{j*.19}s"><span class="star-position">{escape(label)}</span><div class="card-orbit" aria-hidden="true"><b>{symbol}</b></div><h3>{escape(c)}</h3><span class="meaning">{escape(meaning)}</span></div>',unsafe_allow_html=True)
    with st.expander("星牌图鉴 · 四大星域 / 24 张原创星牌"):
        for name,(symbol,cards) in e.FAMILIES.items():
            st.markdown(f"**{symbol} {name}**")
            for group in (cards[:3],cards[3:]):
                for col,card in zip(st.columns(3),group):
                    col.markdown(f'<div class="catalog-card"><b>{CARD_SYMBOLS[card]} {escape(card)}</b><small>{escape(k.deck[card])}</small></div>',unsafe_allow_html=True)
    if not x:return
    if not S.body:
        if st.button("生成解读 / 同牌重试",type="primary",use_container_width=True):
            try:S.body=k.generate(a,x)
            except ValueError:st.error("生成失败，请用原牌重试");return
            st.rerun()
        return
    st.subheader("星牌解读")
    show_report(S.body)
    l,r=st.columns(2)
    saved=any(row["id"]==x["id"] for row in k.reports(a))
    if saved:l.success("已保存到个人中心")
    elif l.button("保存到个人中心",use_container_width=True):
        k.save(a,x["id"],S.body);st.rerun()
    if r.button("结束本轮，返回首页",use_container_width=True):
        S.pop("draw",None);S.pop("body",None);go("用户首页",cid=None,tid=None,journey_report=None)
    if saved:
        st.markdown("#### 把启发变成一个行动")
        st.info(e.ACTIONS[x["cards"][-1]])
        if not any(v["r"]==x["id"] for v in k.actions(a)):
            if st.button("加入我的行动计划",use_container_width=True):
                k.set_action(a,x["id"]);st.rerun()
        else:st.success("已加入星轨档案，可以随后复盘")
    bridge(x["id"],S.body)


def archive():
    st.markdown("### 心情轨迹与行动复盘")
    st.caption("记录仅代表你自己的感受与尝试，不是心理评估；公开演示关闭或刷新会话后可能丢失。")
    moods=k.moods(a);actions=k.actions(a)
    c1,c2,c3=st.columns(3)
    c1.metric("记录心情",len(moods))
    c2.metric("行动计划",len(actions))
    c3.metric("已复盘",sum(bool(row["review"]) for row in actions))
    if moods:
        st.dataframe(pd.DataFrame([{"日期":r["day"],"心情":r["mood"]} for r in moods]),hide_index=True,use_container_width=True)
    for row in actions:
        with st.container(border=True):
            st.markdown(f"**{row['topic']} · {row['cards']}**")
            st.write(row["action"])
            if row["review"]:st.caption("上次复盘："+row["review"])
            review=st.radio("我的行动复盘",e.REVIEWS,index=e.REVIEWS.index(row["review"]) if row["review"] in e.REVIEWS else 2,horizontal=True,key="review"+row["r"])
            if st.button("保存复盘",key="save_review"+row["r"]):
                k.review_action(a,row["r"],review);st.rerun()
    st.markdown("### 历史星牌报告")
    date = st.text_input("按 UTC 日期查找，例如 2026-12，也可留空") if private else ""
    rows = k.reports(a, date)
    st.caption(
        f"找到 {len(rows)} 份报告。删除会清除关联行动计划及 AI 上下文，人工授权需在我的工单另行撤回。"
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
    data = {r["id"]: r for r in k.rooms(a)}
    if not data:
        st.info("还没有树洞会话。")
        if st.button("新建独立会话",type="primary"): independent()
        return
    current = S.get("cid")
    left,right=st.columns([2,1],vertical_alignment="bottom")
    c = left.selectbox("切换会话", list(data),
        index=list(data).index(current) if current in data else 0,
        format_func=lambda i: f"星夜 #{i}" + (" · 已结束" if data[i]["closed"] else ""),
        key=f"room_choice_{current}")
    if right.button("新建独立会话",use_container_width=True): independent()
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
        st.info("已授权 AI · " + r["summary"])
        if st.button("撤回 AI 授权"):
            k.end(a, c)
            st.rerun()
    chat_col, service_col=st.columns([1,1],gap="large")
    with chat_col:
        st.markdown("#### AI 陪伴")
        st.caption("实时 AI 对话" if k.is_online() else "离线情境案例 · 无需 API，可连续选择问题体验对话。回复为预设演示，不是真实模型生成。")
        style=st.radio("选择陪伴风格",list(e.STYLES),horizontal=True,key="style_"+str(c))
        st.caption(e.STYLES[style])
        history=k.history(a,c)
        if not history: st.caption("还没有对话，选择一句示例开始交流。")
        for q, b in history:
            st.chat_message("user").text(q)
            st.chat_message("assistant").text(b)
        with st.form("talk" + str(c), clear_on_submit=True):
            q = st.text_input("这一刻你想聊什么？", max_chars=500) if private else st.selectbox("选择演示案例",list(k.DEMO_DIALOGUES))
            if st.form_submit_button("发送",type="primary") and q:
                k.chat(a, c, q, style)
                st.rerun()
    with service_col:
        st.subheader("人工客服")
        active = next((t for t in k.tickets(a) if t["c"]==c and t["state"] not in ("done","cancelled")),None)
        if active:
            st.info(f"在办工单 #{active['id']} · {states[active['state']]}")
            if st.button("查看在办工单"):
                go("我的工单",tid=active["id"])
        else:
            st.caption("本会话暂无在办工单，可发起申请。")
            st.caption("可自愿转接员工，由服务工作台完成反馈。" + ("协作模式下请退出后用对应账号重新登录。" if collab else "公开演示可用同页角色切换模拟客服流程。"))
        st.caption(
            "按在线排班受理，无固定值守时间。同会话仅限一张在办单，结束后可再次申请，无法保证即时回复。"
        )
        if not active:
            context = k.service_context(a, c)
            suggested = context["suggested"] if context["suggested"] in k.cats else k.cats[0]
            cat = st.selectbox("类别", k.cats, index=k.cats.index(suggested), key=f"apply_cat_{c}_{suggested}")
            summaries = k.topic_summaries(cat)
            with st.form(f"human{c}", clear_on_submit=True):
                if private:
                    s = st.text_area(
                        "仅向本单负责人提供以下文字",
                        value=k.apply_summary_default(context, cat, True),
                        max_chars=300,
                        key=f"apply_private_{c}_{cat}_{int(bool(context['summary']))}",
                    )
                    if context["summary"]:
                        st.caption("已带入本次授权给 AI 的摘要，可按需修改后再单独授权给人工。")
                else:
                    s = st.selectbox("授权摘要", summaries, key=f"apply_summary_{c}_{cat}")
                for note in k.consistency_notes(context["suggested"], cat, s if isinstance(s, str) else ""):
                    st.warning(note + " 仍可继续提交，摘要也可以改。")
                hints = []
                if context["topic"]:
                    hints.append(f"报告主题「{context['topic']}」")
                if context["inferred"]:
                    hints.append(f"最近对话「{context['inferred']}」")
                if context["suggested"]:
                    source = "和".join(hints) if hints else "当前话题"
                    st.caption(f"已参考{source}，预选「{context['suggested']}」。类别与话题不一致时会提示，不会直接拦截。")
                if context["topic"] and context["inferred"] and context["topic"] != context["inferred"]:
                    st.caption(f"报告主题是「{context['topic']}」，最近对话更接近「{context['inferred']}」。继续学业主链并交给 Service Staff-B 时，请把类别改回「学业」。")
                ok = st.checkbox("我单独授权人工服务读取上述摘要")
                if st.form_submit_button("确认申请",type="primary",use_container_width=True):
                    if not ok or not str(s).strip():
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


actions={"accept":"接单","process":"提交反馈","finish":"服务完成","rate":"用户评价","cancel":"取消申请","revoke":"撤回授权","followup":"用户追问","answer":"补充回复","退回待分配":"退回待分配"}


def waited(ts):
    return f"{max(0, (dt.datetime.now().timestamp() - ts) / 60):.1f} 分钟"
role_names={"user":"用户","staff":"服务人员","ops":"运营","admin":"管理员"}

def reason_label(reason):
    parsed = k.split_assign_reason(reason)
    if not parsed:
        return actions.get(reason, reason or "") if reason else ""
    head, candidates, suffix = parsed
    ranking = "、".join(
        f"{k.display_name(name)}（{load} 单，{utc(last) if last else '未分配过'}）"
        for name, load, last in candidates
    )
    return head + "排序：" + ranking + suffix

def show_timeline(i):
    with st.expander("流转时间线",expanded=True):
        events=k.timeline(a,i)
        if not events:
            st.caption("历史合成样本，未记录派单快照；不以当前负荷反推。")
        for e in events:
            title=actions.get(e["action"],e["action"])
            move=f" · {k.display_name(e['old']) or '未分配'} → {k.display_name(e['new'])}" if e["new"] and e["new"]!=e["old"] else ""
            note=reason_label(e["reason"]) if role!="user" and e["reason"] and e["reason"]!=e["action"] else ""
            st.markdown(f'<div class="event-line"><strong>{escape(title+move)}</strong><small>{escape(utc(e["ts"]))}</small>'+ (f'<small>{escape(note)}</small>' if note else "")+'</div>',unsafe_allow_html=True)


def orders():
    if role in ("ops", "admin") and st.button("批量重试待分配"):
        k.retry(a)
        st.rerun()
    if st.button("刷新工单"):
        st.rerun()
    rows = k.tickets(a)
    if role in ("ops", "admin"):
        pending = sorted((x for x in rows if x["state"] == "pending" and not x["seed"]), key=lambda x: (x["ts"], x["id"]))
        seed_pending = sum(x["state"] == "pending" and x["seed"] for x in rows)
        if pending:
            st.subheader("待分配队列 · 按等待时长")
            st.dataframe(
                [{"工单": x["id"], "类别": x["cat"], "自申请起等待": waited(x["ts"]), "申请 UTC": utc(x["ts"])} for x in pending],
                hide_index=True,
                use_container_width=True,
            )
            st.caption("供给恢复后可在此重试，或到经营看板更新排班；更新排班后会自动重试一次。家庭默认没有在线人员，需先补技能并上线。")
        if seed_pending:
            st.caption(f"另有 {seed_pending} 张种子工单待分配，不计入上面的业务队列。")
    if not rows:
        st.info("暂无工单")
    active_states = ("pending","assigned","accepted","processing")
    if role == "staff":
        live_rows = [x for x in rows if not x["seed"]]
        for col,(label,sts) in zip(st.columns(3), [("待接单",("assigned",)),("跟进中",("accepted","processing")),("已完成",("done",))]):
            col.metric(label,sum(x["state"] in sts for x in live_rows))
        seed_open = sum(x["seed"] and x["state"] not in ("done", "cancelled") for x in rows)
        if seed_open:
            st.caption(f"另有 {seed_open} 张种子工单未完成，不计入上面的业务待接单。")
    if rows:
        seed_rows = [x for x in rows if x["seed"]]
        live_only = [x for x in rows if not x["seed"]]
        if role == "staff" and not live_only:
            st.info("当前没有业务工单。种子排班样本只用于负荷演示，不进入接单和处理。")
            if seed_rows:
                seed_items = {x["id"]: x for x in seed_rows}
                seed_choice = st.selectbox(
                    "种子工单",
                    [None] + list(seed_items),
                    format_func=lambda i: "不查看种子工单" if i is None else f"#{i} · {seed_items[i]['cat']} · {states[seed_items[i]['state']]} · 种子",
                    key="seed_ticket_choice",
                )
                rows = [seed_items[seed_choice]] if seed_choice else []
            else:
                rows = []
        else:
            locator = live_only if role == "staff" else rows
            if role == "staff" and seed_rows:
                st.caption(f"种子工单单独列出：{len(seed_rows)} 张，不进入上面的业务定位列表。")
            ordered = sorted(locator, key=lambda x:(x["state"] not in active_states,x["ts"] if x["state"] in active_states else -x["ts"],x["id"]))
            items = {x["id"]:x for x in ordered}
            selected = S.get("tid")
            if selected not in items:
                selected = None
            idx = list(items).index(selected) if selected in items else 0
            chosen = st.selectbox("定位工单",list(items),index=idx,key=f"ticket_choice_{selected}",
                format_func=lambda i:f"#{i} · {items[i]['cat']} · {states[items[i]['state']]} · {k.display_name(items[i]['w']) or '未分配'}")
            if chosen != S.get("tid") and not (role == "staff" and S.get("seed_ticket_choice")):
                if role=="user":
                    room = next(r for r in k.rooms(a) if r["id"]==items[chosen]["c"])
                    if S.get("cid") != room["id"]:
                        S.pop("draw",None); S.pop("body",None)
                        S.update(cid=room["id"],journey_report=room["r"])
                S.tid=chosen
                st.rerun()
            if role == "staff" and seed_rows:
                seed_items = {x["id"]: x for x in seed_rows}
                seed_choice = st.selectbox(
                    "种子工单",
                    [None] + list(seed_items),
                    format_func=lambda i: "不查看种子工单" if i is None else f"#{i} · {seed_items[i]['cat']} · {states[seed_items[i]['state']]} · 种子",
                    key="seed_ticket_choice",
                )
                if seed_choice:
                    chosen = seed_choice
                    items = {**items, **seed_items}
            rows=[items[chosen]]
    for x in rows:
        i = x["id"]
        s = x["state"]

        def act(label, action, v=None):
            if st.button(label, key=action + str(i),type="primary" if action in ("accept","process","finish","rate") else "secondary"):
                k.change(a, i, action, v)
                st.rerun()

        with st.container(border=True):
            st.markdown(f'<span class="ticket-status {escape(s)}">{escape(states[s])}</span>',unsafe_allow_html=True)
            st.subheader(f"工单 #{i} · {x['cat']}")
            if x["w"] and x["owner_online"] == 0:
                matched = "负责人已离线 · " + k.display_name(x["w"])
            elif x["w"]:
                matched = "已匹配 " + k.display_name(x["w"])
            else:
                matched = "尚未匹配负责人"
            st.caption(f"负责人：{k.display_name(x['w']) or '等待匹配'} ｜ 申请 {utc(x['ts'])}")
            clock = k.ticket_clock(a, i)
            st.info(
                f"当前状态：{states[s]} ｜ 自申请起等待 {waited(clock['applied'])} ｜ 当前状态已停留 {waited(clock['state'])} ｜ {matched}"
            )
            if x["w"] and x["owner_online"] == 0 and x["seed"]:
                st.caption("这是种子工单，仍留在原负责人名下，不会自动重派进真实负荷。")
            elif x["w"] and x["owner_online"] == 0:
                st.warning("负责人已离线。未完成业务工单应退回待分配，供给恢复后可重试匹配。")
            if s == "pending" and role == "user":
                st.warning("暂无在线匹配人员，申请已进入队列。可继续等待，或取消本次申请。")
            elif s == "pending":
                st.warning("暂无在线匹配人员，申请已进入队列。供给恢复后可重试匹配。")
            if x["accepted"]: st.caption(f"首次接单 {utc(x['accepted'])} ｜ 完成 {utc(x['done'])}")
            if role in ("user", "staff"):
                st.markdown("**本单授权摘要**")
                st.write(x["summary"] or "授权已撤回")
                if x["reply"]:
                    st.success("服务反馈 · " + x["reply"])
                if x["followup"]:
                    st.write("用户追问 · " + x["followup"])
                if x["followup_reply"]:
                    st.success("补充回复 · " + x["followup_reply"])
                if x["score"]:
                    st.info(f"评分 {x['score']} / 5" + (f" · {x['note']}" if x["note"] else ""))
            elif x["score"]:
                st.info(f"评分 {x['score']} / 5" + (f" · {x['note']}" if x["note"] else ""))
            if (
                role == "user"
                and s in ("pending", "assigned")
                and any(event["action"] in ("转派", "退回待分配") for event in k.timeline(a, i))
            ):
                st.caption("负责人已变更。此前反馈和追问已清空，需由新负责人重新接单。")
            if role == "user":
                if s == "processing" and x["reply"] and not x["followup"] and not x["revoked"]:
                    follow = st.text_input("还可以追问一次", max_chars=300, key=f"f{i}") if private else st.selectbox("还可以追问一次", ["还想确认下一步先做什么", "这一步大概需要准备什么"], key=f"f{i}")
                    if st.button("提交追问", key=f"follow{i}"):
                        k.change(a, i, "followup", follow)
                        st.rerun()
                if s == "done" and not x["score"]:
                    score = st.slider("评分", 1, 5, 4, key=f"s{i}")
                    note = st.text_input("可选：哪里有帮助，哪里还想调整", max_chars=200, key=f"n{i}") if private else st.selectbox("可选文字评价", ["", "回复对下一步有帮助", "等待时间可以接受", "还希望补充具体安排"], key=f"n{i}")
                    if st.button("提交评价", key="rate" + str(i), type="primary"):
                        k.change(a, i, "rate", score, note)
                        st.rerun()
                if not x["revoked"]:
                    if s not in ("done","cancelled"):
                        act("取消申请", "cancel")
                    act("撤回人工授权并清除回复（未完成单将取消）", "revoke")
            elif role == "staff":
                if x["seed"]:
                    st.caption("这是种子排班样本，用于负荷演示，不进入接单和处理。")
                elif x["owner_online"] == 0:
                    st.warning("你当前离线，不能接单或处理工单。")
                else:
                    if s == "assigned":
                        act("接单", "accept")
                    if s == "accepted":
                        act(
                            "记录处理",
                            "process",
                            st.text_input("给用户的回复", key=f"r{i}", max_chars=500) if private else st.selectbox("员工服务示例反馈",["先列清单，再按期限排序","今天先完成最小任务"],key=f"r{i}"),
                        )
                    if s == "processing":
                        if x["followup"] and not x["followup_reply"]:
                            answer = st.text_input("回复用户追问", key=f"a{i}", max_chars=500) if private else st.selectbox("补充回复示例", ["先完成最小任务，再决定是否继续"], key=f"a{i}")
                            if st.button("提交补充回复", key=f"answer{i}", type="primary"):
                                k.change(a, i, "answer", answer)
                                st.rerun()
                        elif not x["followup"] or x["followup_reply"]:
                            act("完成服务", "finish")
            elif s not in ("done", "cancelled"):
                if x["seed"]:
                    st.caption("这是种子排班样本，留在原负责人名下，不进入手动派单或转派。")
                else:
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
                        w = st.selectbox("指定在线人员", opts, key=f"w{i}",format_func=k.display_name)
                        if st.button("派单或转派", key=f"d{i}"):
                            k.dispatch(a, i, w)
                            st.rerun()
            show_timeline(i)
    if role in ("ops", "admin"):
        st.subheader("流转日志")
        logs=[{"工单":r["t"],"时间 UTC":utc(r["ts"]),"操作人":k.display_name(r["actor"]),"角色":role_names.get(r["role"],r["role"]),"动作":actions.get(r["action"],r["action"]),"原负责人":k.display_name(r["old"]),"新负责人":k.display_name(r["new"]),"依据":reason_label(r["reason"])} for r in k.logs(a)]
        st.dataframe(logs,hide_index=True,use_container_width=True)


def dashboard():
    st.subheader("实时调度 · 优先关注等待")
    waiting={(r["state"], r["seed"]): r for r in k.backlog(a)}
    for col, key, label in zip(
        st.columns(3),
        (("pending", 0), ("assigned", 0), ("assigned", 1)),
        ("业务待分配", "业务待接单", "种子待接单"),
    ):
        row = waiting.get(key, {})
        col.metric(label, row.get("n", 0), help="种子工单单独列出，不计入业务待接单和业务等待")
        col.caption(f"最久自申请起等待 {row.get('oldest', 0):.1f} 分钟" if row else "暂无等待")
    seed_pending = waiting.get(("pending", 1), {})
    if seed_pending:
        st.caption(f"另有种子待分配 {seed_pending['n']} 张，最久自申请起等待 {seed_pending.get('oldest', 0):.1f} 分钟。")
    one,two,three=st.columns(3)
    if one.button("前往工单调度"): go("工单调度",tid=None)
    if two.button("重试待分配"): k.retry(a); st.rerun()
    if three.button("查看运营分析"): go("运营分析")
    days = st.radio("滚动窗口（天）", [7, 30, 90], horizontal=True)
    st.button("刷新数据")
    st.caption(
        "按各对象创建时间入组，统计截至当前的结果。进入率按去重报告。会话、转人工率、AI 摘要授权率、工单、完成率、平均等待、满意度和评价覆盖率只统计业务对象；种子会话和种子工单单独列出。等待取本次接单减最近一次派单或转派，满意度按有效评分。不要把演示口径写成真实绩效。"
    )
    gap_rows = k.gaps(a)
    if gap_rows:
        st.subheader("类别供给")
        st.dataframe(gap_rows, hide_index=True, use_container_width=True)
        st.caption("默认在线覆盖学业、职业、人际关系、自我认知、情感探索和每日灵感。家庭默认没有在线人员，需先补技能并上线，再重试待分配。主类别不等于全部可接类别，请看下方服务类别。")
        if any(row["缺口"] for row in gap_rows):
            st.warning("有类别存在待分配需求，但当前没有在线可接人员。管理员可调整排班或补充技能，保存后系统会自动重试一次。")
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
                ).update_xaxes(type="category").update_yaxes(dtick=1).update_layout(height=280,margin=dict(l=15,r=12,t=25,b=12)),
                use_container_width=True,
            )
    st.subheader("实时负荷 · 全部未完成且未取消")
    staff = [dict(x) for x in k.roster(a)]
    live_load, seed_load = {}, {}
    for ticket in k.tickets(a):
        if ticket["w"] and ticket["state"] not in ("done", "cancelled"):
            bucket = seed_load if ticket["seed"] else live_load
            bucket[ticket["w"]] = bucket.get(ticket["w"], 0) + 1
    st.caption("默认在线覆盖：A 学业与每日灵感，B 学业，C 学业、自我认知与情感探索，E 职业与人际关系。D 离线表示当前不接新单。家庭默认没有在线人员，需先补技能并上线，再重试。在办量含种子排班样本，用于派单排序；业务在办和种子在办分开列出。")
    st.dataframe([{"人员":k.display_name(r["name"]),"主类别":r["cat"],"服务类别":r["skills"],"在线状态":"在线" if r["online"] else "离线","最近分配 UTC":utc(r["last"]) if r["last"] else "暂无","在办量":r["n"],"业务在办":live_load.get(r["name"],0),"种子在办":seed_load.get(r["name"],0)} for r in staff],hide_index=True,use_container_width=True)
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
                        S.schedule_staff = name
                        st.rerun()
        if S.get("newstaff"):
            st.success("已创建人员 " + S.newstaff)
        names = [x["name"] for x in staff]
        if S.get("schedule_staff") not in names:
            S.schedule_staff = S.newstaff if S.get("newstaff") in names else names[0]
        w = st.selectbox(
            "排班人员",
            names,
            format_func=k.display_name,
            key="schedule_staff",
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
            k.save_roster(a, w, cat, extra, on)
            pending_before_retry = sum(x["state"] == "pending" and not x["seed"] for x in k.tickets(a))
            k.retry(a)
            matched = pending_before_retry - sum(x["state"] == "pending" and not x["seed"] for x in k.tickets(a))
            S.notice = (
                f"{k.display_name(w)} · {cat} · "
                + ("在线" if on else "离线，未完成业务工单已退回待分配，种子工单仍留在原负责人名下")
                + f" · 已自动重试待分配，新匹配 {matched} 张"
            )
            st.rerun()


st.caption("✦ 赛博天机阁 · CYBER STAR CARD · V3.15" + (" · 在线模型" if k.is_online() else " · 离线模拟"))
try:
    if "a" not in S:
        left,right=st.columns([1.27,1],gap="large",vertical_alignment="center")
        with left:
            st.markdown(f'<div class="login-hero"><h1>赛博星牌</h1><p>在星光之间，探索此刻、整理思绪、找回行动的勇气。</p><div class="login-art">{astral_art()}</div></div>',unsafe_allow_html=True)
        with right:
            st.markdown('<div class="login-panel"><h2>进入天机阁</h2><p>选择业务角色，开启星牌探索或进入服务工作台。</p></div>',unsafe_allow_html=True)
            with st.form("login"):
                name = st.text_input("账号") if private else st.selectbox("演示账号",k.DEMO_ACCOUNTS,format_func=k.display_name)
                pw = st.text_input("密码", type="password") if private or collab else "Star!2026"
                if st.form_submit_button("进入天机阁",type="primary",use_container_width=True,icon=":material/auto_awesome:"):
                    name = k.resolve_demo_name(name)
                    S.role = k.login(name, pw)
                    S.a = name
                    S.update({key: value for key, value in k.resume(name).items() if value is not None})
                    st.rerun()
            st.caption("演示账号：Nancy · Service Staff-A 至 E · Operations · System Administrator")
            if collab:
                st.caption("本机协作模式使用文件库。每个浏览器各自登录一个账号，刷新后工单仍在。同页交接已关闭，换角色请退出后重新登录。预置密码均为 Star!2026。通知只出现在本应用侧栏，不会发短信或邮件。")
            else:
                st.caption("公开演示用同一标签页切换角色，便于课堂展示。每个浏览器会话使用独立内存库，刷新或新开标签页后本次数据可能清空。本机多人协作请用 STARCARD_COLLAB=1 启动。")
        if private:
            st.caption("课程演示预置密码 Star!2026；请勿使用真实密码。")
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
    st.sidebar.markdown('<div class="sb-brand"><div class="brandmark">✧</div><div><b>赛博星牌</b><small>CYBER STAR CARD</small></div></div>',unsafe_allow_html=True)
    role_label={"user":"用户","staff":"服务人员","ops":"运营","admin":"管理员"}[role]
    st.sidebar.markdown(f'<div class="identity"><i></i><div><b>{escape(k.display_name(a))}</b><small>{role_label}</small></div></div>',unsafe_allow_html=True)
    rows = k.notices(a)
    unread = sum(not row["seen"] for row in rows)
    title = f"通知 · {unread} 条未读" if unread else "通知"
    with st.sidebar.expander(title, expanded=bool(unread)):
        if not rows:
            st.caption("暂无通知")
        for row in rows[:12]:
            mark = "未读 · " if not row["seen"] else ""
            st.caption(mark + row["body"])
        if unread and st.button("全部标为已读", key="read_notices"):
            k.read_notices(a)
            st.rerun()
        if collab and st.button("刷新通知", key="refresh_notices"):
            st.rerun()
    page = S.get("page", next(iter(nav)))
    for p in nav:
        if st.sidebar.button(
            p, use_container_width=True, type="primary" if page == p else "secondary",icon=NAV_ICONS[p]
        ):
            go(p)
    if not private and not collab:
        # Explicit same-tab hand-off, no previous identity's widget state retained. Public demo only.
        target_options=k.DEMO_ACCOUNTS
        options=[n for n in target_options if n!=a]
        current_ticket=next((t for t in k.tickets(a) if t["id"]==S.get("tid")),None)
        recommended=current_ticket["w"] if role=="user" and current_ticket else None
        st.sidebar.divider()
        target=st.sidebar.selectbox("演示角色交接",options,index=options.index(recommended) if recommended in options else 0,
            key=f"handoff_{a}_{S.get('tid')}",format_func=k.display_name)
        if recommended in options: st.sidebar.caption(f"当前工单负责人：{k.display_name(recommended)}")
        if st.sidebar.button("切换角色并保留当前工单",use_container_width=True):
            db=S.get("_db"); tid=S.get("tid")
            newrole=k.login(target,"Star!2026")
            allowed={t["id"]:t for t in k.tickets(target)}
            S.clear(); S.update(a=target,role=newrole,_intro_seen=True)
            if db is not None:
                S["_db"]=db
            if tid in allowed:
                S.tid=tid
                S.page="我的工单" if newrole=="user" else "服务工作台" if newrole=="staff" else "工单调度"
                if newrole=="user":
                    S.cid=allowed[tid]["c"]
                    room=next(r for r in k.rooms(target) if r["id"]==S.cid)
                    S.journey_report=room["r"]
            st.rerun()
    if st.sidebar.button("退出登录"):
        db=S.get("_db")
        S.clear()
        if db is not None:
            S["_db"]=db
        S["_intro_seen"]=True
        st.rerun()
    page = S.get("page", next(iter(nav)))
    page_header(page)
    if collab:
        @st.fragment(run_every=8)
        def live_collab():
            fresh = k.notices(a)
            pending = [row for row in fresh if not row["seen"]]
            if pending:
                st.info("未读通知：" + pending[0]["body"])
            ticket_rows = k.tickets(a)
            current = next((row for row in ticket_rows if row["id"] == S.get("tid")), None)
            if current is None and role in ("user", "staff"):
                current = next((row for row in ticket_rows if not row["seed"] and row["state"] not in ("done", "cancelled")), None)
            clock_marks = ()
            if current and page in ("我的工单", "服务工作台", "工单调度", "用户首页"):
                clock = k.ticket_clock(a, current["id"])
                clock_marks = (waited(clock["applied"]), waited(clock["state"]))
                st.caption(
                    f"实时工单 #{current['id']} · {states[current['state']]} ｜ 自申请起等待 {clock_marks[0]} ｜ 当前状态已停留 {clock_marks[1]}"
                )
            snap = (
                tuple((row["id"], row["seen"], row["body"]) for row in fresh),
                tuple((row["id"], row["state"], row["w"], row["seed"]) for row in ticket_rows),
                clock_marks,
            )
            previous = S.get("_live_snap")
            S._live_snap = snap
            if previous is not None and previous != snap:
                st.rerun()
        live_collab()
    nav[page]()
except ValueError as e:
    st.warning(str(e))

