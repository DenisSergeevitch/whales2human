"""Falsification tests on synthetic inputs. No user data files required."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import formal
import gate
import horizon
import power
import renew
import timing
import windows
from windows import Mark


def outside(i,s,count=4,bout="A"):
    return Mark("2016-04-24","test","rec",bout,i,0,F(s-2),F(s-1),F(s-1),count,True)


def reply(i,s,end=None):
    return Mark("2016-04-24","test","rec","A",i,1,F(s),F(s+1 if end is None else end),None,5,True)


def hidden(q,h,a):
    return (q-h,F(9,10)-q+h,a*h,a*(F(1,10)-h),(1-a)*F(1,10))


class Controls(unittest.TestCase):
    def test_edges(self):
        a=outside(1,0)
        self.assertEqual(windows.count([a,reply(2,0)],"primary")["oracle"],0)
        self.assertEqual(windows.count([a,reply(2,10)],"primary")["oracle"],1)
        self.assertEqual(windows.count([a,reply(2,11)],"primary")["oracle"],0)
        v=windows.count([a,outside(2,10),reply(3,10),reply(4,20)],"primary")
        self.assertEqual(v["oracle"],2)

    def test_shared_answer(self):
        g=[outside(1,0),outside(2,1),reply(3,3)]
        t=windows.count(g,"primary")
        self.assertEqual((t["eligible_with_onset"],t["oracle"]),(2,1))
        self.assertEqual(renew.local(g,"primary","none")["distinct"],1)

    def test_busy_unanswered(self):
        g=[outside(1,0),outside(2,5),reply(3,11)]
        v=renew.local(g,"primary","none")
        self.assertEqual([v[i] for i in ("distinct","best_fixed","onset","fixed")],[1,1,0,0])

    def test_matched_past(self):
        a=outside(1,10)
        # A later call can use the first one, never the reverse.
        for x,expected in [(outside(2,12),[2]),(outside(2,-55),[]),(outside(2,1,5),[]),
                           (outside(2,1,bout="B"),[]),(outside(2,-49),[1]),
                           (outside(2,-51),[1]),(outside(2,F(-5101,100)),[])]:
            active=windows.inventory([a,x,reply(3,13)],"near")[0]
            self.assertEqual([i for _,i,_ in active],expected)

    def test_new_trigger(self):
        g=[outside(1,0),reply(2,1,3),outside(3,3.5),reply(4,5)]
        v=renew.local(g,"primary","active")
        self.assertEqual([v[i] for i in ("fixed","end","end1")],[1,2,1])
        self.assertEqual(renew.local(g,"primary","quiet")["end"],2)

    def test_busy_screen(self):
        g=[outside(1,0),reply(2,-1,1),reply(3,4)]
        self.assertEqual(renew.local(g,"primary","none")["end"],1)
        self.assertEqual(renew.local(g,"primary","active")["end"],0)

    def test_exact_small_timing(self):
        # Half-second lattice. A simultaneous interval never sums to more
        # than one contribution. Exhaust without relying on interval sorting.
        rng=random.Random(271)
        for _ in range(120):
            cues=sorted(map(F,rng.sample(range(24),4)))
            starts=sorted(map(F,rng.sample(range(34),4)))
            for both in (True,False):
                feasible=[]
                for t in cues:
                    valid=[t+1+F(z,2) for z in range(-2 if both else 0,3)
                           if any(t+1+F(z,2)<b<=t+11+F(z,2) for b in starts)]
                    feasible.append([None]+valid)
                best=0
                for c in product(*feasible):
                    ss=sorted(v for v in c if v is not None)
                    if all(y-x>=10 for x,y in zip(ss,ss[1:])):
                        best=max(best,len(ss))
                self.assertEqual(timing.forward(cues,starts,F(1),both),best)
                self.assertEqual(timing.reverse(cues,starts,F(1),both),best)

    def test_all_horizons(self):
        g=[outside(1,0),outside(2,5),reply(3,5),reply(4,10)]
        t=horizon.best(g,"primary",windows.totals(g)["primary"])
        self.assertEqual((t["max_packed"],t["first_argmax_s"]),(2,5.0))
        self.assertEqual(t["fixed"]["10"]["packed"],1)

    def test_no_discrimination_and_boundary(self):
        self.assertEqual(power.best(0)[2],F(1,20))
        self.assertEqual(power.best(19,F(0))[2],F(1,20))
        self.assertEqual(power.first(),617)
        self.assertLess(power.best(616)[2],F(4,5))
        self.assertGreater(power.best(617)[2],F(4,5))

    def test_selector_masks(self):
        for d in (F(1,40),F(1,20),F(1,10)):
            self.assertEqual(hidden(F(1,2),0,0),hidden(F(1,2)+d,d,0))
        p=hidden(F(1,2),0,F(1,2))
        q=hidden(F(11,20),F(1,10),F(1,2))
        erase=lambda v:(v[0]+v[2],v[1]+v[3],v[4])
        self.assertNotEqual(p,q)
        self.assertEqual(erase(p),erase(q))
        self.assertEqual(q[0]+2*q[2],F(11,20))

    def test_marginal_counterexample(self):
        # Under either law both single-bit marginals are fair.
        laws=[{(a,b):F(q if a==b else 100-q,200) for a,b in product(range(2),repeat=2)}
              for q in (99,1)]
        for dist in laws:
            for k in (0,1):
                self.assertEqual(sum(v for ab,v in dist.items() if ab[k]),F(1,2))
        self.assertEqual([dist[0,1]+dist[1,0] for dist in laws],[F(1,100),F(99,100)])

    def test_gate_is_not_an_acceptance(self):
        for bad in (-1, .25, True):
            with self.assertRaises(ValueError):gate.screen(bad)
        self.assertEqual(gate.screen(613)["adaptive_conditional_odds_11_over_9"]["status"],"rule_out")
        self.assertEqual(gate.screen(614)["adaptive_conditional_odds_11_over_9"]["status"],"inconclusive")
        self.assertEqual(gate.screen(614)["independent_match_50_to_55_percent"]["status"],"rule_out")

    def test_input_pins(self):
        with TemporaryDirectory() as t:
            file=Path(t)/"mismatch"
            file.write_text("different")
            with self.assertRaises(ValueError):
                windows.checked(file,windows.D19)

    def test_rejected_proof(self):
        if SDK is None:
            self.skipTest("Pass Lean bin directory to exercise kernel negatives")
        with self.assertRaisesRegex(ValueError,"Elaboration or kernel failure"):
            formal.build(SDK,False,("Choice","4*(l-u) ≤ h","4*(l-u) > h"))
        with self.assertRaisesRegex(ValueError,"Elaboration or kernel failure"):
            formal.build(SDK,False,("Witness","712380379","722380379"))
        v=formal.build(SDK,False)
        original="\n".join(v["axioms"])
        for damaged in (original.replace("Choice.odds","Choice.price"),
                        original.replace("propext","sorryAx"),original+"\nPANIC",
                        "\n".join(v["axioms"][1:])):
            with self.assertRaises(ValueError):formal.validate(damaged)


if __name__=="__main__":
    SDK=sys.argv[1] if len(sys.argv)>1 else None
    unittest.main(argv=sys.argv[:1],verbosity=2)
