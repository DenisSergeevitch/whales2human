"""Small edge cases plus an optional audit of the full output tables."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quiet_compare import build, label, match
from quiet_detect import copies


class Examples(unittest.TestCase):
    def test_mark_boundaries_and_split_rows(self):
        t = np.array([1.,1.1,1.2,1.3])
        rows = [np.array([1.001,1.7]),np.array([1.099,1.9])]
        v = label(t, rows, np.concatenate(rows))
        self.assertEqual((v["missing"],v["partial"],v["full"],v["same"],v["not_one"]),
                         (0,1,0,1,1))
        later = [t+.00101]
        u = label(t, later, later[0])
        self.assertEqual((u["missing"],u["miss2"]),(1,0))

    def test_span_boundaries_and_contrast(self):
        def train(start,level):
            return dict(t=start+np.arange(4)*.125, db=level, ipi=3., corr=.9, snr=25)
        rec = "CETI23-002"
        rows = [train(0.,30.),train(.0625,36.),train(.4375,29.)]
        # Touching exactly would count the same detected peak twice.
        with self.assertRaises(AssertionError):
            build({rec:rows},{},{rec:[rows[1]["t"]]})
        # Leave room for the independent +/-1 ms annotation tolerance.
        rows[2] = train(.4375+.0021,29.)
        v = build({rec:rows},{},{rec:[rows[1]["t"]]})
        self.assertEqual(v.kind.tolist(),["quiet","loud","solo"])
        self.assertEqual(v.missing.tolist(),[1,0,1])

    def test_delayed_copy(self):
        t = np.array([.1,.24,.45,.65,.78])
        self.assertTrue(copies(t,t+.071))
        self.assertFalse(copies(t,t+np.arange(5)*.03))

    def test_no_reuse_and_maximum_count(self):
        # The cheapest individual edge leaves the second target unmatched.
        d = pd.DataFrame(dict(rec=["a"]*4+["b"], n=[5]*5, duration=[.6]*5,
                              db=[40,44,40,36,44], start=[0,1,2,3,4]))
        p = match(d,d.start<2,d.start>=2)
        self.assertEqual(set(zip(p.test_db,p.base_db)),{(40,36),(44,40)})

    def test_outputs_if_supplied(self):
        if folder is None:
            self.skipTest("supply output directory for the data check")
        for name,total,n,files,q,c in [("wave",1013,107,10,85,75),
                                       ("spectral",993,123,14,104,86)]:
            d = pd.read_csv(folder/(name+"-trains.csv"))
            p = pd.read_csv(folder/(name+"-pairs.csv"))
            self.assertEqual((len(d),d.rec.nunique()),(total,33))
            self.assertEqual((len(p),p.test_rec.nunique(),p.test_missing.sum(),p.base_missing.sum()),
                             (n,files,q,c))
            self.assertTrue((d.missing+d.partial+d.full==1).all())
            self.assertTrue(((p.test_rec==p.base_rec)&p.base_solo&(p.test_delta>=6)).all())
            self.assertTrue(((p.test_db-p.base_db).abs()<=4).all())
            self.assertTrue(((p.test_n-p.base_n).abs()<=1).all())
            self.assertTrue((p.test_duration/p.base_duration).between(.5,2).all())
            ids = [(r,t) for s in ("test_","base_") for r,t in zip(p[s+"rec"],p[s+"start"])]
            self.assertEqual(len(set(ids)),2*n)


folder = None
if __name__=="__main__":
    if len(sys.argv)==2:
        folder = Path(sys.argv.pop())
    unittest.main()
