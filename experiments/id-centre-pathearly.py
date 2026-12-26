"""One early clock per S19A pair, frozen before searching later recordings."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys


def split(ctx):
    train,test,trimmed = {},{},{}
    for t in sorted({tag for pair in ctx['tags_list'] for tag in pair}):
        recordings = defaultdict(set)
        for i in ctx['bytag'][t]:
            recordings[ctx['rec'][i]].add(i)
        order = sorted(recordings,key=lambda r:(min(ctx['start'][i] for i in recordings[r]),r))
        train[t] = set().union(*(recordings[r] for r in order[:len(order)//2]))
        end = max((ctx['start'][i]+D(ctx['rows'][i]['Duration']) for i in train[t]),default=D('-Infinity'))
        late = set(ctx['bytag'][t])-train[t]
        test[t] = {i for i in late if ctx['start'][i]>end}
        trimmed[t] = late-test[t]
        assert not {ctx['rec'][i] for i in train[t]} & {ctx['rec'][i] for i in late}
    return train,test,trimmed


def predict(ctx,both,train,test,reverse=False):
    early = dict(ctx,bytag={tag:sorted(lines) for tag,lines in train.items()})
    predictions,folds = {},{}
    for ta,tb in ctx['tags_list']:
        if reverse:
            ta,tb = tb,ta
        votes = both['votes'](early,ta,tb)
        assert all(a in train[ta] and b in train[tb] for a,b,d in votes)
        fold = both['fit'](early,votes,None,set())
        folds[ta,tb] = fold
        d = fold['offset']
        for a in sorted(test[ta]):
            residual = {}
            if d is not None:
                for b in sorted(test[tb]):
                    e = abs(ctx['start'][b]-ctx['start'][a]-d)
                    if e<=1:
                        residual[b] = e
            predictions[a,tb] = both['choose'](ctx,a,residual)
    return predictions,folds


def run(inputs,blind_driver,both_driver):
    if sha256(Path(both_driver).read_bytes()).hexdigest()!='f3545f4f4e94cb29c578615e47481cde7d143c41c287031cf9a210b7205b56d8':
        raise ValueError('Expected #3342 id-centre-pathboth.py')
    both = runpy.run_path(str(both_driver))
    ctx = both['load'](inputs,blind_driver)
    train,test,trimmed = split(ctx)
    predictions,folds = predict(ctx,both,train,test)
    listed,unique = ctx['catalogue']()
    return dict(ctx=ctx,both=both,rows=ctx['rows'],train=train,test=test,trimmed=trimmed,
                predictions=predictions,folds=folds,listed=listed,unique=unique)


def summarize(data):
    ctx = data['ctx']
    train,test,trimmed = (data[k] for k in ('train','test','trimmed'))
    targets = defaultdict(set)
    for a,b in data['listed']:
        targets[a,ctx['rows'][b]['Tag']].add(b)
    records,panels = [],[]
    for (ta,tb),fold in data['folds'].items():
        date = ctx['rows'][ctx['bytag'][ta][0]]['Date']
        pair = ta+'-'+tb
        panel = dict(date=date,pair=pair,clock=fold['status'])
        for side,t in [('A',ta),('B',tb)]:
            panel[side+'_REC'] = len({ctx['rec'][i] for i in ctx['bytag'][t]})
            panel[side+'_train'] = len(train[t])
            panel[side+'_trimmed'] = len(trimmed[t])
            panel[side+'_test'] = len(test[t])
        panels.append(panel)
        for a in ctx['bytag'][ta]:
            truth = targets[a,tb]
            label = 'unique' if any((a,b) in data['unique'] for b in truth) else 'ambiguous' if truth else 'unlisted'
            c = Counter(queries=1)
            if a in train[ta]:
                c['early_A'] = 1
            elif a in trimmed[ta]:
                c['trim_A'] = 1
            else:
                p = data['predictions'][a,tb]
                pool = p['pool']
                assert pool<=test[tb]
                calibrated = fold['offset'] is not None
                c.update(late_A=1,calibrated=int(calibrated),window=int(bool(pool)),singleton=int(len(pool)==1))
                if truth:
                    if not truth & test[tb]:
                        c['trim_B' if truth & trimmed[tb] else 'early_B'] = 1
                    elif not calibrated:
                        c['no_clock'] = 1
                    elif not truth & pool:
                        c['outside'] = 1
                    else:
                        c['found'] = 1
                for m in ('nearest','prefix','confirmed'):
                    if p[m] is not None:
                        c[m] = 1
                        if truth:
                            c[m+('_agree' if p[m] in truth else '_disagree')] = 1
            records.append((date,pair,label,c))
    assert len(records)==977
    fields = 'queries early_A trim_A late_A calibrated window singleton early_B trim_B no_clock outside found'.split()
    fields += [m+s for m in ('nearest','prefix','confirmed') for s in ('','_agree','_disagree')]
    out = []
    for scope in sorted({r[0] for r in records})+sorted({r[1] for r in records})+['all','without_Mar31']:
        for label in ('all','unique','ambiguous','unlisted'):
            stats = Counter()
            for date,pair,kind,c in records:
                if label in ('all',kind) and (scope in ('all',date,pair) or (scope=='without_Mar31' and date!=ctx['MARCH'])):
                    stats.update(c)
            if stats:
                if label in ('unique','ambiguous'):
                    assert sum(stats[k] for k in ('early_B','trim_B','no_clock','outside','found'))==stats['late_A']
                out.append(dict(scope=scope,label=label,**{k:stats[k] for k in fields}))
    return out,panels


if __name__=='__main__':
    for suffix,rows in zip(('.csv','.split.csv'),summarize(run(*sys.argv[1:]))):
        with Path(__file__).with_suffix(suffix).open('w',newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
