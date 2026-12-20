"""Regression tests for the distinction between scoring and review coverage."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from forecast import SEC, Call
from review import make, read, score
from timing import jobs_for, project


class ReviewEdges(unittest.TestCase):
    def test_scored_crossing_survives_a_missing_handle(self):
        # The fifth arrival at the crossing belongs to the second minute.
        for center, limit, available in [(160, 221, "down_pre"), (61, 221, "down_post")]:
            with self.subTest(center=center):
                event = dict(tag="x", t=center-10, sample=10*(center-10),
                             tau=center, target=1, return_sample=None)
                trace = (np.ones(limit*10)*30, np.zeros(limit*10), SEC//10)
                marks = tuple(center*SEC - i*SEC//5 for i in range(4, -1, -1))
                dives, jobs = project([event], [Call(2, "x", 1, marks)], trace)
                self.assertEqual(dives[0]["tests"]["any_30m"], (0, 1))
                self.assertEqual([x["window"] for x in jobs], [available])
                with tempfile.TemporaryDirectory() as tmp:
                    folder = Path(tmp)
                    make(jobs, folder)
                    key = read(folder / "operator/key.csv")
                    form = read(folder / "rater/review.csv")
                    form[0]["status"] = "COMPLETE"
                    self.assertEqual(score(key, form)["down_before_vs_after"]["complete"], 0)

    def test_exact_edges_and_one_tick_overrun(self):
        event = dict(tag="x", t=55)
        def clips(t, end):
            return list(jobs_for(event, t, None, [], end))
        both = clips(65*SEC, 130*SEC)
        self.assertEqual([(i["start_s"], i["end_s"]) for i in both],
                         [("0.00", "70.00"), ("60.00", "130.00")])
        self.assertEqual([j["window"] for j in clips(65*SEC-1, 130*SEC)], ["down_post"])
        self.assertEqual([j["window"] for j in clips(65*SEC, 130*SEC-1)], ["down_pre"])
        none = clips(61*SEC, 122*SEC)
        self.assertEqual(none, [])
        with tempfile.TemporaryDirectory() as tmp:
            make(none, Path(tmp))
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_return_clip_independent_of_descent(self):
        row = dict(tag="x", t=55)
        jobs = list(jobs_for(row, 65*SEC, 190*SEC, [(65*SEC, 189*SEC)], 251*SEC))
        self.assertEqual([r["window"] for r in jobs], ["down_pre", "down_post", "up_pre"])
        self.assertEqual(jobs[-1]["kept_seconds"], "59")
