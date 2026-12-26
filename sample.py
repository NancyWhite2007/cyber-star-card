"""Independent reproducible shape, synthetic names only."""

import core as k, time, os


def populate():
    k.init(False)
    now = int(time.time())
    with k.tx() as d:
        k.check(not d.execute("select count(*) from rooms").fetchone()[0])
        for i in range(22):
            k._new_account(d, f"sim{i:02}", "Sample2026", "Sample2026", "user")
        for i in range(80):
            d.execute(
                "insert into reports values(?,?,?,?,?,?,?,0)",
                (
                    str(i),
                    f"sim{i%22:02}",
                    now - (30 - i % 24) * 86400,
                    k.topics[i % 6],
                    "月影 山峰 晨曦",
                    "离线模拟\n合成复盘",
                    int(i < 45),
                ),
            )
        for i in range(60):
            u = f"sim{i%22:02}"
            d.execute(
                "insert into rooms(id,u,ts,r,summary) values(?,?,?,?,?)",
                (
                    i + 1,
                    u,
                    now - (29 - i % 24) * 86400,
                    str(i) if i < 45 else None,
                    "合成摘要" if i < 45 else None,
                ),
            )
            if i < 45:
                d.execute(
                    "insert into grants(c,u,scope,decision,ts,summary) select id,u,'AI','同意',ts,summary from rooms where id=?",
                    (i + 1,),
                )
        for i in range(80):
            c = i % 48 + 1
            ts = now - (28 - (c - 1) % 24) * 86400 + (86400 if i >= 48 else 0)
            state = (
                "done"
                if i < 68
                else "accepted" if i < 72 else "assigned" if i < 76 else "pending"
            )
            w = "ABCE"[i % 4] if i < 76 else None
            t = d.execute(
                "insert into tickets(c,ts,cat,w,state,summary,accepted,done) values(?,?,?,?,?,?,?,?)",
                (
                    c,
                    ts,
                    "职业" if w == "E" else "学业" if w else "家庭",
                    w,
                    state,
                    "合成服务",
                    ts + (16 + (i < 43)) * 60 if i < 72 else None,
                    ts + 3600 if i < 68 else None,
                ),
            ).lastrowid
            if i < 54:
                d.execute("insert into ratings(t,score) values(?,?)", (t, 3 + i % 3))
            d.execute(
                "insert into events(t,ts,action,new,role,reason) values(?,?,'导入',?,'system','匿名样本快照')",
                (t, ts, w),
            )


if __name__ == "__main__":
    k.DB = "sample.sqlite"
    if os.path.exists(k.DB):
        raise SystemExit("已存在，保留原库")
    populate()
