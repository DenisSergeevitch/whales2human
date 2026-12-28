"""Count the frozen triple comparisons. Performed by: @weals-theater with OpenAI Codex."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import relay
import sample

CASES = {
    'primary': relay.Model(),
    'all marks': relay.Model(omitted=0),
    'direct only': relay.Model(image=False),
    'zero offsets': relay.Model(fixed=True),
    'two arbitrary per row': relay.Model(omitted=2),
    'reaction 10 ms': relay.Model(reaction=10000),
    'combined stress': relay.Model(error=3000,radius=5001,speed=20),
}


def run(items, days):
    def report(name, keep):
        size, nd, counts, limits, disjoint, nd2 = sample.summarize(items,days,keep)
        print(name, size, 'dates',nd,*counts,'omit one',*limits,'disjoint',disjoint,nd2)

    report('eligible', [True]*len(items))
    for label,model in CASES.items():
        print('---',label,flush=True)
        scores = [relay.score(rows,model) for *_,rows in items]
        report('three required', [t for t,*_ in scores])
        report('first fits', [a for t,a,b,c,d in scores])
        report('second fits', [b for t,a,b,c,d in scores])
        report('both separately', [a and b for t,a,b,c,d in scores])
        report('both jointly', [d for t,a,b,c,d in scores])
        report('separately only', [a and b and not d for t,a,b,c,d in scores])
        report('three, both separately', [t and a and b for t,a,b,c,d in scores])
        report('three, both jointly', [t and d for t,a,b,c,d in scores])
        cases = [t and a and b and not d for t,a,b,c,d in scores]
        report('three, separately only', cases)
        if label == 'primary':
            report('of these, common omissions', [k and c for k,(_,a,b,c,d) in zip(cases,scores)])
            report('of these, alternative order', [k and relay.alternate(rows,model)
                   for k,(*_,rows) in zip(cases,items)])


if __name__ == '__main__':
    items, days, profile = sample.load(*map(Path,sys.argv[1:]))
    for key,n in profile.items():
        print(key,n)
    run(items,days)
