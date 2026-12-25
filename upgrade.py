import sqlite3, time, os


def backup(path):
    if os.path.isfile(path):
        with sqlite3.connect(path) as d:
            if d.execute("pragma user_version").fetchone()[0] in (1, 2):
                with sqlite3.connect(str(path) + ".pre3-" + str(time.time_ns())) as b:
                    d.backup(b)


def migrate(d):
    for q in [
        "alter table ratings rename to oldratings",
        "alter table events rename to oldevents",
        "alter table tickets rename to oldtickets",
        """create table tickets(id integer primary key,c integer not null references rooms,ts real not null,cat text not null,w text references staff,state text default 'pending' check(state in ('pending','assigned','accepted','processing','done','cancelled')),summary text,accepted real,done real,reply text,revoked real)""",
        "insert into tickets select * from oldtickets",
        "create unique index active on tickets(c) where state not in ('done','cancelled')",
        "create table ratings(t integer primary key references tickets,score integer not null check(score between 1 and 5))",
        "insert into ratings select * from oldratings",
        "create table events(id integer primary key,t integer references tickets,ts real,actor text references accounts,action text,old text,new text,role text,reason text)",
        "insert into events(t,ts,actor,action,old,new,role,reason) select e.*,a.role,'历史记录' from oldevents e left join accounts a on actor=name",
        "drop table oldratings",
        "drop table oldevents",
        "drop table oldtickets",
        "create index workload on tickets(w,state)",
        "create table skills(w text references staff,cat text not null,primary key(w,cat))",
        "insert into skills select name,cat from staff",
        "create unique index owner on rooms(id,u)",
        "create unique index tc on tickets(id,c)",
        """create table grants(id integer primary key,c integer not null,u text not null,t integer unique,scope text not null check(scope in ('AI','人工')),decision text check(decision in ('同意','拒绝','未知')),ts real,summary text,revoked real,foreign key(c,u) references rooms(id,u),foreign key(t,c) references tickets(id,c),check((scope='AI')=(t is null)))""",
        """insert into grants(c,u,scope,decision,ts,summary,revoked) select id,u,'AI',case when summary is null then '未知' else '同意' end,ts,summary,revoked from rooms""",
        """insert into grants(c,u,t,scope,decision,ts,summary,revoked) select c,u,tickets.id,'人工','同意',tickets.ts,tickets.summary,tickets.revoked from tickets join rooms on rooms.id=c""",
        """create trigger sync_ai after update of revoked on rooms begin update grants set summary=null,revoked=new.revoked where c=new.id and scope='AI' and revoked is null and decision='同意';end""",
        """create trigger sync_staff after update of revoked on tickets begin update grants set summary=null,revoked=new.revoked where t=new.id;end""",
        """create trigger grant_staff after insert on tickets begin insert into grants(c,u,t,scope,decision,ts,summary) select new.c,u,new.id,'人工','同意',new.ts,new.summary from rooms where id=new.c;end""",
        "pragma user_version=3",
    ]:
        d.execute(q)
