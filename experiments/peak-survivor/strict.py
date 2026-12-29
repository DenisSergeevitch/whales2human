"""Remove matched blocks before applying the optional B3 window mask."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import io
from pathlib import Path
from runpy import run_path
import sys


def report(rows, scores):
    print('blocks events windows singletons',len({r['minute']//600 for r in rows}),
          len({r['event'] for r in rows}),len(rows),sum(r['n']==1 for r in rows))
    for label in ('earlier','common'):
        chosen = [r for r in rows if r['n']==1 and r['past'] is not None
                  and (label=='earlier' or r['future'] is not None)]
        groups = defaultdict(set)
        for r in chosen:
            groups[r['event'][:2],r['receiver']].add(r['past'])
        nights = Counter(d for d,event in {(r['night'],r['event']) for r in chosen})
        print(label,'event counts',sorted(nights.values()),'qualifying',sum(n>=10 for n in nights.values()),
              'groups',len(groups),'changing',sum(len(g)==2 for g in groups.values()))
        for method in (('past','remote') if label=='earlier' else ('past','future','remote')):
            print(method,'decided correct events nights accuracy',*scores(chosen,method)[1:])


def run(helper):
    transfer = run_path(str(helper))
    main = transfer['main']
    p = main['p']
    pool = transfer['panels']()['new_block']
    matches = {mode:set() for mode in 'MSNBF'}
    sites = {}
    export = p['Exports'](None,None)
    with redirect_stdout(io.StringIO()):
        minutes,_ = p['load'](main['DATA'],export)
        for t,site,event,targets in p['opportunities'](minutes,export):
            sites[event] = site
            for mode in matches:
                if {row[1] for row in p['coverage'](t,mode,targets)}=={'C','W'}:
                    matches[mode].add(t//600)
    blocks = {r['minute']//600 for r in pool}
    print('matched and overlapping blocks', {k:(len(v),len(v & blocks)) for k,v in matches.items()})
    assert not blocks & matches['M']
    forbidden = set.union(*matches.values())
    strict = [r for r in pool if r['minute']//600 not in forbidden]
    clean = [r for r in strict if r['minute']>=p['MOVED'] or
             (r['receiver']!='B3' and sites[r['event']]!='B')]
    for label,rows in [('original',pool),('all modes',strict),('also B3',clean)]:
        print(label)
        report(rows,main['scores'])


if __name__ == '__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('transfer.py'))
