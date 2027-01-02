"""T02 correction for 106a. Preserve the two unmodified original readers and their guards."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]
OFF = Decimal('30625')


def verified(file, digest):
    path = ROOT/file
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('Review revised program '+file)
    return run_path(str(path))


def archive():
    clock = verified('target_clock.py',
                     'c4603a7b3532fb6b10a7c3464c7b8723981f832809f2a39018a7eef6d5e33724')
    bouts = verified('target-clock-bouts/score.py',
                     '5a4c855e5df01432f846498c6803f20b743b451e3bbef9294453d736348b5418')
    transfer = verified('return-disagreements/score.py',
                        '8c7ebed0d4330771bbbc1f09aa53f2ab1cd486be28ac75c93f293edb65a8f238')
    return clock,bouts,transfer


def audit(folder, clock, bouts, transfer):
    src = folder/'S01/sperm-whale-dialogues.csv'
    alt = folder/'S19A/sw103a.csv'
    if sha256(alt.read_bytes()).hexdigest()!=clock['HASHES'][1]:
        raise ValueError('Unexpected S19A version')
    with redirect_stdout(StringIO()):
        train,test,unsplit = transfer['load'](folder)  # archived 103 and both May checks
        groups,bad = clock['read']([src])
        labels,_,_ = bouts['conversations'](groups,alt)
        trials = bouts['risk_set'](clock,groups,bad,{})
    calls = {c.row:c for v in groups.values() for c in v}
    day = {c.row:c for k,v in groups.items() if k.startswith('sw106a') for c in v}
    late = {j for j,c in day.items() if c.start>=OFF}
    own = {j for j in late if day[j].b}
    if len(late)!=59 or len(own)!=25:
        raise ValueError('Late S01 annotation count changed')
    with alt.open(encoding='utf-8-sig',newline='') as f:
        tags = Counter(int(Decimal(r['Focal'])) for r in csv.DictReader(f)
                       if r['Tag'].lower()=='sw106a' and Decimal(r['TsTo'])>=OFF)
    if tags!={1:25,0:34}:
        raise ValueError('Late S19A annotation count changed')
    rejected = {x.rows for x in trials if late.intersection(x.rows)}
    veto = {x.rows for x in trials if own.intersection(x.rows)}
    prefix = {k:[c for c in v if c.row not in late] for k,v in groups.items()}
    # A role can be disputed by a similar start from a different tag, never
    # by another role-1 annotation in its own tag. Check every 106 tag present.
    with src.open(newline='') as f:
        others = {r['REC'][2:6] for r in csv.DictReader(f) if r['REC'].startswith('sw106')}
    print('S01 views with ordinal 106:', sorted(others))
    print('Late calls credited to B / other, S01 and S19A:', len(own),len(late-own))
    print('Late B rows disputed by another view:',sorted(own & bad))
    if own & bad:
        raise ValueError('Recheck cross-view veto')
    rebuilt = list(clock['events'](prefix,bad,views=()))
    cut = [x for x in trials if x.rows not in rejected]
    if rebuilt!=cut:
        raise ValueError('A retained triple changed, including its cell or alternate')
    spanning = [x.rows for x in cut if x.rec[2:6]=='106a' and calls[x.rows[1]].start+8>=OFF]
    print('Retained windows spanning tag-off:',spanning)
    if spanning:
        raise ValueError('Inspect all censored windows before proceeding')
    print('Rejected triples present only under one of the two rules:',sorted(rejected^veto))
    for x in trials:
        if x.rows in rejected:
            print('removed',x.rec,x.rows,'A start',calls[x.rows[1]].start,'scored',x.lag>1,'early',x.lag<=3)
    if len(trials)!=142 or len(train)!=103 or len(test)!=82 or len({c.day for c in test})!=8:
        raise ValueError('Reconcile with the published inventory')
    return src,groups,trials,labels,train,test,unsplit,late,own


def results(title, parent, train, test, unsplit):
    print('\n',title,sep='')
    print('training cells: age <2, count <3, early, n, p')
    prob = {}
    for cell in product((False,True),repeat=2):
        rows = [x for x in train if x.cell==cell]
        hits = sum(x.early for x in rows)
        prob[cell] = Fraction(1+hits,len(rows)+2)
        print(cell,hits,len(rows),prob[cell])
    compare = parent['describe']
    for name,rows in [('all',test),('disagreements',[x for x in test if x.tempo!=x.progress])]:
        scores = [parent['losses'](x,prob[x.cell]) for x in rows]
        print('tempo / progress wins / ties',sum(a<b for h,a,b in scores),
              sum(a>b for h,a,b in scores),sum(a==b for h,a,b in scores))
        compare(rows,prob,name,all_cases=name=='all',details=True)
    for name,rows in [
        ('S01',[x for x in test if x.day in parent['LATER']]),
        ('S04',[x for x in test if x.day in parent['MAY']]),
        ('no near marks',[x for x in test if not x.close]),
        ('clear order',[x for x in test if x.lead is not None and abs(x.lead)>Decimal('.004')]),
        ('unsplit',unsplit),
        ('without April 1',[x for x in test if x.day!='091b'])]:
        compare(rows,prob,name)
    parent['rotations'](test,prob)
    parent['calibration'](train,test,prob)
    return prob


def earlier(name, bouts, src, groups, trials, labels, train):
    print('\n',name,sep='')
    print('triples, at A5, half second, both',len(trials),
          sum(x.lag<=x.span for x in trials), sum(x.lag<=Decimal('.5') for x in trials),
          sum(x.lag<=min(x.span,Decimal('.5')) for x in trials))
    cases = bouts['fit'](trials)
    first = {(x.rec.split('/')[0],x.rows,x.cell,x.lag,x.span) for x in train}
    second = {(x.rec,x.rows,x.cell,x.lag,x.span) for x in trials if x.lag>1}
    if first!=second or len(cases)!=len(train):
        raise ValueError('Transfer training differs from conversation audit')
    print('group n early movable informative history updated gain mean_shuffle tail decimal minimum')
    for group,lab,cycle in [('REC',{},False),('Bout',labels,False),('rotation',labels,True)]:
        bouts['report'](group,cases,lab,rotate=cycle)
    for day in sorted({x.rec[2:6] for x in cases}):
        reduced = bouts['fit'](trials,omit=day)
        bouts['report']('omit '+day,reduced,labels)
    bouts['prior_check'](src,groups,trials,cases,labels)


def export(train, test, late, path):
    """Minimal grouped counts for a source-free re-fit of both principal losses."""
    counts=Counter()
    for sample, records in [('train',train),('test',test)]:
        for x in records:
            key=(sample,x.day,int(x.day=='106a' and bool(late.intersection(x.rows))),
                 *map(int,x.cell),int(x.early),int(x.tempo),int(x.progress))
            counts[key]+=1
    with path.open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('sample tag after_cut young sparse early tempo progress n'.split())
        for k,n in sorted(counts.items()):
            out.writerow([*k,n])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--rows',action='store_true')
    p.add_argument('--export',type=Path,help='write grouped tallies for the offline check')
    a=p.parse_args()
    clock, bouts, transfer = archive()
    src, groups, trials, labels, train, test, unsplit, late, own = audit(a.folder,clock,bouts,transfer)
    if a.export:
        export(train,test,late,a.export)
    print('Test days and counts unchanged:',sorted(Counter(x.day for x in test).items()))
    sets = {}
    for name,mask in [('published',set()),('cut',late),('veto25',own),('omit106a',None)]:
        def allowed(x):
            return x.rec[2:6]!='106a' if mask is None else not mask.intersection(x.rows)
        subset = [x for x in trials if allowed(x)]
        fitted = [x for x in train if allowed(x)]
        retrace=next((k for k,v in sets.items() if v==(subset,fitted)),None)
        if retrace is not None:
            print(name,'same earlier and training rows as',retrace)
            continue
        sets[name]=subset,fitted
        earlier(name+' earlier',bouts,src,groups,subset,labels,fitted)
        prob=results(name+' transfer',transfer,fitted,test,unsplit)
        if a.rows:
            for x in test:
                print('test',name,x.day,x.rec,x.rows,x.cell,prob[x.cell],
                      x.tempo,x.progress,x.early,transfer['fmt'](transfer['losses'](x,prob[x.cell])))


if __name__=='__main__':
    main()
