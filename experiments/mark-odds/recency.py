"""Post-score alias check. Verify both the one-pass and original eligibility screens."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

r=runpy.run_path(str(Path(__file__).with_name('replay.py')))


def inspect(name,recs,anchors):
    short=0
    for rec in recs:
        w=[x.t for x in rec.codas if x.focal==1]
        short+=sum(b-a<=1 for a,b in zip(w,w[1:]))
    print(name,'W intervals at most one second',short)
    print('joined scored n last_W last_C age_rule_diff last_rule_diff')
    for cue in (1,0):
        for resolved in (1,0):
            count=Counter()
            for k in anchors:
                if int(k.y is not None)!=resolved or k.cue!=cue:
                    continue
                now=k.t+1
                past=[x for x in k.home.codas if x.t<=now]
                recent=max(x.t for x in past if x.focal==0)
                age=now-recent
                assert age<=D('.990') if cue else age>=D('1.010')
                last=max(past,key=lambda x:(x.t,x.line))
                side=1-last.focal
                count[side]+=1
                count['age']+=int((age<1)!=cue)
                count['last']+=int(side!=cue)
            print(cue,resolved,count[0]+count[1],count[0],count[1],
                  count['age'],count['last'])
            assert count['last']==count['age']==0


def run(folder,script):
    api,rows=r['read'](folder,script)
    # Rebuild the ten scored-view rosters before applying dispute labels.
    view=api.Study([c for c in rows if c.tag in r['ORDER'][3:]])
    assert len(view.all)==807 and len(view.cases)==767
    inspect('one_pass',view.recs,view.all)
    api.mark_disputed(rows)
    original=api.Study([c for c in rows if c.tag in r['ORDER']])
    assert len(original.all)==846 and len(original.cases)==806
    inspect('T1806',original.recs,original.all)


if __name__=='__main__':
    run(*sys.argv[1:])
