import streamlit as st, pandas as pd, plotly.express as px, datetime as dt
import decisions as f, core as k


def finance(a):
    k.roster(a)
    st.caption("模拟独立台账 · 单位 元 · 不读取工单完成量、等待时长或满意度，不执行支付，也不能用当前演示工单推导利润。")
    d = pd.DataFrame(
        f.monthly, columns="月份 收入 成本 成本预算 推广预算 推广发生".split()
    )
    d["经营利润"] = d.收入 - d.成本
    d["成本偏差"] = d.成本 - d.成本预算
    d["推广偏差"] = d.推广发生 - d.推广预算
    base=d.iloc[-1]
    for col,label,val in zip(st.columns(3),["12 月收入","12 月成本","12 月经营利润"],[base.收入,base.成本,base.经营利润]):
        col.metric(label,f"¥{val:,.2f}")
    st.plotly_chart(px.bar(d,x="月份",y=["收入","成本","经营利润"],barmode="group",color_discrete_sequence=["#72d5db","#a88cff","#7dccaa"]).update_xaxes(type="category",title=None).update_yaxes(title="金额（元）",gridcolor="#37516d55").update_layout(height=310,legend_title_text="",margin=dict(l=10,r=12,t=12,b=12),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)"),use_container_width=True)
    with st.expander("查看预算与原始模拟台账"):
        st.dataframe(d,hide_index=True,use_container_width=True)
    st.subheader("12 月 · 定价实验")
    l,r_col=st.columns(2)
    p = l.slider("单价", 1.3, 40.0, 14.9, 0.1)
    r = r_col.slider("转化率 %", 0.0, 12.0, 5.0, 0.1)
    units, delta, preserve, breakeven = f.scenario(p, r)
    a1,a2,a3 = st.columns(3)
    a1.metric("12 月基准利润", "¥5,605.50")
    a2.metric("方案预计利润", f"¥{5605.5+delta:,.2f}", f"{delta:+,.2f} 元")
    a3.metric("维持利润所需转化率", f"{preserve/100:.2f}%" if preserve else "不可达")
    if delta<0: st.warning("方案低于基准利润")
    else: st.success("方案达到或高于基准利润")
    cols = st.columns(4)
    for col, label, val in zip(
        cols,
        ["预计销量", "经营利润变化", "维持原利润销量", "经营保本销量"],
        f.scenario(p, r),
    ):
        col.metric(label, val)
    st.caption("10,000 次访问，原价 19.90、转化 4%，每份边际成本 1.20。其他收支固定。")
    st.subheader("模拟结算")
    value = st.number_input("有效咨询金额", 0.0, 100000.0, 5910.0)
    rate = st.slider("佣金率 %", 0, 100, 20)
    st.info(f"平台佣金 ¥{value*rate/100:,.2f}　 顾问应得 ¥{value*(100-rate)/100:,.2f}")


def filter_view(a):
    today = dt.datetime.now(dt.timezone.utc).date()
    x, y, z, w = st.columns(4)
    start = x.date_input("起始 UTC", today - dt.timedelta(days=29))
    end = y.date_input("截止 UTC", today)
    cat = z.selectbox("类别", ["全部"] + k.cats)
    who = w.selectbox("人员", ["全部", "待分配"] + [r["name"] for r in k.roster(a)],format_func=k.display_name)
    if start > end:
        st.warning("起始日期不得晚于截止日期。")
        return
    df, (n, m) = f.cohort(
        a, start, end, "" if cat == "全部" else cat, "" if who == "全部" else who
    )
    st.caption(
        "工单按申请日与当前负责人筛选。转人工按同期业务会话去重，种子会话不计入分子和分母。"
    )
    st.metric("转人工会话占比",f"{n/m:.1%}" if m else "暂无数据",help=f"匹配会话 {n} / 同期会话 {m}")
    live = df[df.种子 == 0] if len(df) else df
    if len(df):
        seed_n = int((df.种子 == 1).sum())
        st.write(
            f"业务完成 {(live.状态=='done').sum()}/{len(live)}　种子工单 {seed_n}　评分 {live.评分.count()} 份　均分 "
            + (str(round(live.评分.mean(), 2)) if live.评分.count() else "暂无数据")
        )
        st.caption("完成数、评分份数、均分、柱状图和筛选内在办只统计业务工单。等待分钟取本次接单减最近一次派单或转派。种子工单单独列出，并保留在下方明细。")
        labels=dict(pending="待分配",assigned="待接单",accepted="已接单",processing="处理中",done="已完成",cancelled="已取消")
        if len(live):
            plot=live.assign(状态=live.状态.map(labels)).groupby(["日期","状态"]).size().reset_index(name="工单数")
            st.plotly_chart(px.bar(plot,x="日期",y="工单数",color="状态",barmode="stack",color_discrete_map={"待分配":"#d9a7f3","待接单":"#779ce1","已接单":"#b2a0ff","处理中":"#f1c57a","已完成":"#6edfc0","已取消":"#dc8ba1"}).update_xaxes(type="category").update_yaxes(dtick=1,gridcolor="#37516d55").update_layout(height=300,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",margin=dict(l=10,r=10,t=12,b=10)),use_container_width=True)
        else:
            st.caption("当前筛选下没有业务工单。种子工单只出现在下方明细。")
    else:
        st.info("暂无数据")
    active = live[~live.状态.isin(["done", "cancelled"])] if len(live) else live
    st.dataframe(
        [
            {
                "人员": k.display_name(r["name"]),
                "全局在办": r["n"],
                "筛选内在办": int((active.人员 == r["name"]).sum()) if len(active) else 0,
            }
            for r in k.roster(a)
        ]
    )
    st.subheader("筛选工单明细")
    display=df.copy()
    display["人员"]=display["人员"].map(k.display_name)
    display["状态"]=display["状态"].map(dict(pending="待分配",assigned="待接单",accepted="已接单",processing="处理中",done="已完成",cancelled="已取消"))
    st.dataframe(display,hide_index=True,use_container_width=True)
    st.download_button(
        "导出筛选结果 CSV", display.to_csv(index=False).encode("utf-8-sig"), "orders.csv"
    )

