import streamlit as st, pandas as pd, plotly.express as px, datetime as dt
import decisions as f, core as k


def finance(a):
    k.roster(a)
    st.caption("模拟独立台账 · 单位 元 · 不关联人工工单，不执行支付")
    d = pd.DataFrame(
        f.monthly, columns="月份 收入 成本 成本预算 推广预算 推广发生".split()
    )
    d["经营利润"] = d.收入 - d.成本
    d["成本偏差"] = d.成本 - d.成本预算
    d["推广偏差"] = d.推广发生 - d.推广预算
    st.dataframe(d, hide_index=True)
    st.plotly_chart(
        px.bar(d, x="月份", y=["收入", "成本", "经营利润"], barmode="group"),
        use_container_width=True,
    )
    st.subheader("12 月 · 定价实验")
    p = st.slider("单价", 1.3, 40.0, 14.9, 0.1)
    r = st.slider("转化率 %", 0.0, 12.0, 5.0, 0.1)
    units, delta, preserve, breakeven = f.scenario(p, r)
    a1,a2,a3 = st.columns(3)
    a1.metric("12 月基准利润", "¥5,605.50")
    a2.metric("方案预计利润", f"¥{5605.5+delta:,.2f}", f"{delta:+,.2f} 元")
    a3.metric("维持利润所需转化率", f"{preserve/100:.2f}%" if preserve else "不可达")
    st.info("方案低于基准利润" if delta<0 else "方案达到或高于基准利润")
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
    who = w.selectbox("人员", ["全部", "待分配"] + [r["name"] for r in k.roster(a)])
    if start > end:
        st.warning("起始日期不得晚于截止日期。")
        return
    df, (n, m) = f.cohort(
        a, start, end, "" if cat == "全部" else cat, "" if who == "全部" else who
    )
    st.caption(
        "工单按申请日与当前负责人筛选。转人工按同期创建会话去重，分子为有匹配工单的会话，分母为全部同期会话。"
    )
    st.write(f"转人工 {n}/{m}" if m else "转人工 暂无数据")
    if len(df):
        st.write(
            f"完成 {(df.状态=='done').sum()}/{len(df)}　评分 {df.评分.count()} 份　均分 "
            + (str(round(df.评分.mean(), 2)) if df.评分.count() else "暂无数据")
        )
        st.bar_chart(df.groupby(["日期", "状态"]).size().unstack(fill_value=0))
    else:
        st.info("暂无数据")
    active = df[~df.状态.isin(["done", "cancelled"])]
    st.dataframe(
        [
            {
                "人员": r["name"],
                "全局在办": r["n"],
                "筛选内在办": int((active.人员 == r["name"]).sum()),
            }
            for r in k.roster(a)
        ]
    )
    st.dataframe(df)
    st.download_button(
        "导出筛选结果 CSV", df.to_csv(index=False).encode("utf-8-sig"), "orders.csv"
    )

