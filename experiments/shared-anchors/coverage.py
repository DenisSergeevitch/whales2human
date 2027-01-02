"""T-4418. Retrospective clock-day and structurally inactive checks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import anchors
import inventory

def check(path):
    sample=anchors.Sample(path)
    parsed=inventory.initialize(path)
    days=sample.days
    affected,={sample.rows[i].day for i in sample.late}
    omitted,={d for d in days if d.year==2015 and d.timetuple().tm_yday==61}
    assert not {affected, omitted}&{k[0] for k in sample.by}
    print("No links on the late-mark and omitted dates")
    main=sample.runs('main')[0]
    for mode in ('restore','omit_day','no_overlap'):
        assert main==sample.runs(mode)[0]
    print("panel / chronological rank / intervals / interior marks")
    for mode in ('main','clock_days'):
        a=sample.runs(mode)[0]
        assert a==inventory.recover(parsed,mode)[0]
        for rank,d in enumerate(days,1):
            gaps=[gap for run in a.get(d,[]) for gap in run.gaps]
            inside=sum(len(side)for gap in gaps for side in gap)
            if gaps:
                print(mode,rank,len(gaps),inside)
            if mode=='main':
                assert inside==0
        total=sum(len(run.gaps)for group in a.values()for run in group)
        print("intervals",total)

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
