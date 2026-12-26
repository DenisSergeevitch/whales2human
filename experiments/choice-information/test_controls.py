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
import tight
import timing
import windows
from windows import Mark

SDK=None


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

    def test_may_manifest_is_independent_of_unrelated_sources(self):
        from unittest.mock import patch

        name = "inputs.sha256"
        original = (windows.EXP / name).read_text().splitlines()
        may = [line for line in original if line.strip() and not line.lstrip().startswith("#")
               and line.split(maxsplit=1)[1].startswith("S04/") and line.endswith(".xls")]
        self.assertEqual(len(may), 27)
        expected = {line.split()[1]: line.split()[0] for line in may}
        with TemporaryDirectory() as tmp, patch.object(windows, "EXP", Path(tmp)):
            path = Path(tmp) / name
            path.write_text("\n".join(original + ["0" * 64 + "  other/labels.csv"]) + "\n")
            self.assertEqual(windows.manifest(name), expected)
            wrong = "0" * 64 + "  " + may[0].split()[1]
            for rows in (may[1:], may + may[:1], [wrong] + may[1:],
                         may + ["0" * 64 + "  S04/unexpected.xls"]):
                path.write_text("\n".join(rows) + "\n")
                with self.subTest(size=len(rows)), self.assertRaisesRegex(ValueError, "Input mismatch S04"):
                    windows.manifest(name)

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


class ReviewTests(unittest.TestCase):
    def test_local_method_credit(self):
        ledger=Path(__file__).resolve().parents[2]/"SOURCES.md"
        if not ledger.exists():
            self.skipTest("The source ledger requires a repository checkout")
        text=ledger.read_text()
        row=next(line for line in text.splitlines() if "| [T-3315 " in line)
        credit=text.split("\n## S3315C ",1)[1].split("\n## ",1)[0]
        self.assertIn("[S3315C](#s3315c-double-sampling)",row)
        self.assertNotIn("S3263M",row+credit)
        self.assertIn("Charles F. Manski",credit)
        self.assertIn("10.1016/j.ijar.2004.10.006",credit)
        self.assertIn("10.1017/pan.2016.6",credit)

    def test_count_screen_visible_in_guide(self):
        guide=Path(__file__).resolve().parents[2]/"theories/current/chance-summary.md"
        if not guide.exists():
            self.skipTest("The question guide requires a repository checkout")
        lines=guide.read_text().splitlines()
        i=next(j for j,line in enumerate(lines) if "[T-3315]" in line)
        start=i
        while start and lines[start-1].startswith("|"):
            start-=1
        # GitHub omits data cells beyond the table header.
        header=lines[start].strip("|").split("|")
        cells=lines[i].strip("|").split("|")
        self.assertEqual(len(cells),len(header))
        self.assertIn("choice-information/README.md#start-with-a-blinded-count",cells[1])
        self.assertIn("full power check",cells[1])

    def test_uniform_audit_shortfall(self):
        # A known half-audit pair can be easy at 100 despite the uniform minimum.
        null=hidden(F(1,2),0,F(1,2))
        alt=hidden(F(11,20),F(1,10),F(1,2))
        self.assertEqual(null[2],0)
        self.assertGreater(1-(1-alt[2])**100,F(99,100))
        audit="independent_match_with_90_percent_readable"
        for key,n in [("random_half_of_missing",678),("random_quarter_of_missing",801)]:
            for cap in (100,n-1,n):
                result=gate.screen(cap)
                cell=result[audit][key]
                self.assertEqual(cell["shortfall"],n-cap)
                self.assertEqual(cell["status"],"no_uniform_guarantee" if cap<n else "inconclusive")
                self.assertIn("other conditional observation laws",result["interpretation"])
                self.assertIn("selection mechanisms",result["interpretation"])

    def both_readers(self,marks,screen):
        from dataclasses import astuple
        import verify_schedule as second
        first=renew.local(marks,"primary",screen)
        events,responses=second.independent_inputs([astuple(m) for m in marks],"primary","primary")
        other=second.second_arm(events,responses,screen)
        self.assertEqual(first,other)
        return first

    def test_separate_onset_screen(self):
        screens=("none","active","onset_only","quiet")
        # A starts at -2 and issues at 0. Both restrictions include equality.
        for prior,expected in [(reply(2,-3,1),[1,0,1,0]),(reply(2,-2,-1),[1,1,0,0]),
                               (reply(2,-3,0),[1,0,1,0]),(reply(2,0),[1,0,0,0])]:
            with self.subTest(start=prior.start,end=prior.end):
                g=[outside(1,0),prior,reply(3,2)]
                self.assertEqual([self.both_readers(g,s)["end"] for s in screens],expected)
        panel=renew.evaluate(g,{})
        self.assertEqual({k.split("/")[-1] for k in panel},set(screens))

    def test_unknown_and_tied_ends(self):
        unknown=Mark("2016-04-24","test","rec","A",2,1,F(2),None,None,0,True)
        known=reply(5,2,5)
        for tied in ([unknown],[unknown,known],[known,unknown]):
            g=[outside(1,1),*tied,outside(3,15),reply(4,16)]
            totals=self.both_readers(g,"none")
            for policy in ("fixed","onset"):
                self.assertEqual((totals[policy],totals[policy+"_issues"],totals[policy+"_stops"]),(2,2,0))
            for policy in ("end","end1","restart"):
                self.assertEqual((totals[policy],totals[policy+"_issues"],totals[policy+"_stops"]),(1,1,1))
            self.assertEqual(totals["distinct"],2)
        g=[outside(1,1),reply(2,2,3),known,outside(3,4),reply(4,6)]
        self.assertEqual(self.both_readers(g,"none")["end"],1)
        self.assertEqual(self.both_readers([outside(1,4),unknown,known,reply(4,6)],"active")["end"],0)

    def test_horizon_needs_only_onset(self):
        from decimal import Decimal
        import verify_schedule as second
        rows=[("d","v","r","b",1,0,Decimal(-1),Decimal(0),None,4,True),
              ("d","v","r","b",2,1,Decimal(2),None,None,0,True)]
        table={"primary":dict(checked=1,max_packed=1,first_argmax_s=1.0,
                              fixed={"10":dict(packed=1,distinct=1)},any_horizon_distinct=1)}
        self.assertEqual(second.verification_horizons(rows,table),1)

    @staticmethod
    def empty_report():
        return dict(empirical=dict(inventory={},horizons={},clock={},renewal={}),
                    binomial={},audits=dict(half=[],quarter=[],impossible=[]),
                    odds=dict(grid=dict(fails_through=613,passes_by=614,bounds={})))

    def test_receipt_detects_single_field_changes(self):
        from copy import deepcopy
        import replay
        g=[outside(1,1),reply(2,2)]
        inventory=windows.totals(g)["primary"]
        key="primary/primary/active"
        report=self.empty_report()
        e=report["empirical"]
        e["inventory"]["primary"]=inventory
        e["renewal"][key]=renew.evaluate(g,{})[key]
        e["horizons"]["primary"]=dict(max_packed=1,any_horizon_distinct=1)
        baseline=replay.receipt(report)
        paths=[("inventory","primary","largest"),("inventory","primary","days",g[0].day,"cues"),
               ("renewal",key,"largest_by_method","end"),("renewal",key,"largest_by_method","end_issues")]
        for scope in ("total","without_largest"):
            paths.append(("inventory","primary",scope,"cues"))
            paths.append(("renewal",key,scope,"cues"))
            for name in ("fixed","onset","end","end1","restart"):
                paths.append(("renewal",key,scope,name+"_issues"))
        for path in paths:
            with self.subTest(field=path):
                changed=deepcopy(report)
                obj=changed["empirical"]
                for field in path[:-1]:
                    obj=obj[field]
                self.assertIn(path[-1],obj)
                value=obj[path[-1]]
                obj[path[-1]]=value+1 if isinstance(value,int) else "2015-03-02"
                self.assertNotEqual(replay.receipt(changed),baseline)

    def test_tight_summary_without_passing_bound(self):
        # An upper bound equal to the target proves neither failure nor success.
        bounds={1:(F(1,2),F(3,4),0),2:(F(3,4),F(4,5),0)}
        result=tight.summary(bounds,[3,2,2])
        self.assertEqual(result["fails_through"],1)
        self.assertIsNone(result["passes_by"])
        self.assertEqual(list(result["bounds"]),["1","2"])
        self.assertEqual(result["bounds"]["2"],[7500000000,8000000000])

    def test_tight_summary_threshold_and_empty_grid(self):
        empty=tight.summary({},[])
        self.assertEqual(empty["fails_through"],0)
        self.assertIsNone(empty["passes_by"])
        self.assertEqual(empty["bounds"],{})
        bounds={1:(F(3,4),F(4,5),0),2:(F(4,5),F(9,10),0)}
        result=tight.summary(bounds,[1])
        self.assertEqual((result["fails_through"],result["passes_by"]),(0,2))
        self.assertEqual(list(result["bounds"]),["1","2"])

    def test_clock_receipt_survives_sorted_json(self):
        import json
        import replay
        grid={"20":dict(n=3,largest="d",without=2),"100":dict(n=4,largest="e",without=1)}
        report=self.empty_report()
        report["empirical"]["clock"]["test"]=dict(grid=grid)
        original=replay.receipt(report)
        self.assertEqual(original["clocks"]["test"],[3,4])
        self.assertEqual(replay.receipt(json.loads(json.dumps(report,sort_keys=True))),original)
        grid["100"]["largest"]="d"
        self.assertNotEqual(replay.receipt(report),original)


if __name__=="__main__":
    SDK=sys.argv[1] if len(sys.argv)>1 else None
    unittest.main(argv=sys.argv[:1],verbosity=2)
