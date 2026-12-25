import unittest, core as k, decisions as f, sample, tempfile, datetime, os


class V2(unittest.TestCase):
    def test_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            k.DB = tmp + "/new"
            k.init(False)
            c = k.room("luna")
            t = k.apply("luna", c, "家庭", "测试", True)
            k.extra("admin", "B", ["家庭"])
            k.retry("ops")
            assert k.tickets("B")[0]["id"] == t
            k.change("luna", t, "cancel")
            assert k.apply("luna", c, "家庭", "再次", True) != t
            with k.tx() as d:
                assert (
                    d.execute("select summary from grants where t=?", (t,)).fetchone()[
                        0
                    ]
                    is None
                )
                assert not d.execute("pragma foreign_key_check").fetchall()
            assert f.scenario(14.9, 5) == (500, -630, 546, 137)

    def test_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            k.DB = tmp + "/sample"
            sample.populate()
            df, r = f.cohort("ops", "2000-01-01", "2100-01-01")
            assert (
                r == (48, 60)
                and len(df) == 80
                and df.评分.count() == 54
                and (df.状态 == "done").sum() == 68
                and round(df.等待分钟.mean(), 4) == 16.5972
            )
