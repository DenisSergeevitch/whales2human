"""Small synthetic checks, independent of the external archives."""
import runpy
import unittest
from pathlib import Path

import numpy as np

source = runpy.run_path(str(Path(__file__).with_name("score.py")))
Tag, build, tempo, shared, ridge = [source[k] for k in
                                    ("Tag", "build", "tempo", "shared_ends", "ridge")]
NS = 10**9


def tag(name, step, seconds=80):
    time = np.arange(0, seconds*NS, step)
    i = np.arange(10*seconds)
    return Tag(name, time, np.arange(len(time)), 200 + np.sin(i), np.zeros_like(i),
               1 + .01*np.cos(i))


class TestForecast(unittest.TestCase):
    def test_corrected_clocks(self):
        # With zero pair offset, only 078c marks move. Both sensors step.
        for day, later, shifted in (("078", "c", 1), ("091", "b", 0)):
            end = 16460 if shifted else 6550
            a = tag(f"sw15_{day}a", NS//2, end)
            b = tag(f"sw15_{day}{later}", NS*3//5, end)
            recipient = (a, b)[shifted]
            gap = source["clock"](recipient.name, 11230)
            first = (gap[1]+60000+9999)//10000*10
            records = build(a, b, 0, step=11230)
            self.assertFalse(any(gap[0]-10000 < r.t*1000 < gap[1]+60000 for r in records))
            r = next(r for r in records if r.t == first and r.b == recipient.name)
            self.assertEqual(r.x[11], recipient.depth[10*first-113])
            cutoff = (first-5)*NS
            self.assertEqual(r.b_line, (cutoff-shifted*11_230_000_000)//recipient.time[1])

    def test_past_only(self):
        a, b = tag("sw15_000a", NS//2), tag("sw15_000b", NS*3//5)
        def first():
            return next(r for r in build(a, b, 27) if r.b == b.name)
        old = first()
        self.assertEqual(old.t, 70)
        # u=65 on A, t=69.73 on B. No later movement may enter features.
        a.norm[651:] *= 3
        b.norm[698:] *= 2
        a.depth[651:] = b.depth[698:] = 0
        new = first()
        self.assertEqual(old.x, new.x)
        self.assertEqual(old.repeat, new.repeat)
        self.assertAlmostEqual(new.target-old.target, np.log(2))
        b.norm[712] = np.nan
        self.assertFalse(any(r.b == b.name for r in build(a, b, 27)))

    def test_cue_edges(self):
        a = tag("A", NS)
        a.time = np.arange(21)*NS
        self.assertEqual(tempo(a, 22*NS)[1], 0)
        self.assertEqual(tempo(a, 22*NS+1), "few")
        a.time = np.append(a.time, 20*NS+5_000_000)
        self.assertEqual(tempo(a, 20*NS+5_000_000), "close")
        self.assertEqual(tempo(a, 20*NS)[1], 0)

    def test_run_end(self):
        x = np.arange(5)*NS
        y = x + 3*NS + np.arange(5)*3_000_000
        self.assertEqual(shared(x, y).tolist(), [y[-1]])
        y[-1] += 1
        self.assertEqual(len(shared(x, y)), 0)
        self.assertEqual(len(shared(x, y, wide=True)), 4)

    def test_equal_dates(self):
        x = np.ones((5, 1))
        p, _ = ridge(x, x[:1], np.array([4, 0, 0, 0, 0]), ["a", "b", "b", "b", "b"])
        self.assertAlmostEqual(p[0], 2)


if __name__ == "__main__":
    unittest.main()
