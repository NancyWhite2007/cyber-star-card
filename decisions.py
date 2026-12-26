from math import ceil
import core as k
import pandas as pd

monthly = [
    ["2026-10", 9222.6, 9958, 10350, 1800, 1890],
    ["2026-11", 13933.2, 12110, 12400, 2200, 2520],
    ["2026-12", 20304, 14698.5, 14850, 2800, 3150],
]


def scenario(price, rate):
    margin = round(price - 1.2, 2)
    units = round(10000 * rate / 100)
    return (
        units,
        round(units * margin - 7480, 2),
        ceil(7480 / margin) if margin > 0 else None,
        ceil(1874.5 / margin) if margin > 0 else None,
    )


def cohort(a, start, end, cat="", worker=""):
    with k.tx() as d:
        k.guard(d, a, "admin", "ops")
        args = (start, end, cat, cat, worker, worker)
        where = """ from tickets t left join ratings on ratings.t=t.id where date(ts,'unixepoch') between ? and ? and (?='' or cat=?) and (?='' or coalesce(w,'待分配')=?)"""
        frame = pd.read_sql_query(
            """select id 编号,date(ts,'unixepoch') 日期,cat 类别,w 人员,state 状态,round((accepted-coalesce((select max(e.ts) from events e where e.t=t.id and e.action in ('派单','转派') and e.ts<=t.accepted), ts))/60,3) 等待分钟,score 评分,seed 种子"""
            + where,
            d,
            params=args,
        )
        ratio = d.execute(
            """select count(distinct case when t.id is not null then rooms.id end),count(distinct rooms.id) from rooms left join tickets t on rooms.id=t.c and t.seed=0 and (?='' or cat=?) and (?='' or coalesce(w,'待分配')=?) where date(rooms.ts,'unixepoch') between ? and ? and not exists (select 1 from tickets s where s.c=rooms.id and s.seed=1)""",
            args[2:] + args[:2],
        ).fetchone()
        return frame, tuple(ratio)
