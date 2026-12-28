"""Enumerate every outcome of a unique-hit gate, including all exact ties."""
import csv
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
core = runpy.run_path(str(HERE/'retrieve.py'))


def pools(blocks,quality):
    for block in blocks.values():
        for i,r in block.items():
            peers = [(j,s) for j,s in block.items()
                     if abs(r['med_ici_s']-s['med_ici_s'])<=D('.15')]
            if len(peers)<2:
                continue
            for x,y in core['PATHS']:
                own = rival = second = D('Infinity')
                for j,s in peers:
                    if quality and min(r[x+'_q'],s[y+'_q'])<2:
                        continue
                    d = abs(r[x+'_ipi_ms']-s[y+'_ipi_ms'])
                    if i==j:
                        own = d
                    elif d<=rival:
                        second,rival = rival,d
                    else:
                        second = min(second,d)
                yield r['ocean'],own,rival,second


def count(rows,t):
    ok = sum(a<=t<b for a,b,c in rows)
    removed = sum(b<=t<c for a,b,c in rows)
    wrong = sum(b<=t<c and a>t for a,b,c in rows)
    return ok,ok+wrong,removed


def run(blocks):
    values = {D(0),D('.15')}
    for block in blocks.values():
        for a in block.values():
            for b in block.values():
                if abs(a['med_ici_s']-b['med_ici_s'])<=D('.15'):
                    for x,y in core['PATHS']:
                        values.add(abs(a[x+'_ipi_ms']-b[y+'_ipi_ms']))
    original = list(csv.DictReader((HERE/'counts.csv').read_text().splitlines()))
    for rule in ('unique','quality'):
        pool = list(pools(blocks,rule=='quality'))
        joint = values.copy()
        for ocean in ('Atlantic','Pacific'):
            rows = [r[1:] for r in pool if r[0]==ocean]
            n = len(rows)
            ref, = [r for r in original if r['rule']==rule and r['ocean']==ocean
                    and r['omitted_ordinal']=='none']
            assert count(rows,D('.15'))==tuple(int(ref[k]) for k in ('correct','issued','removed_issued'))
            best = None
            cover = correct = 0
            passes = set()
            for t in values:
                ok,issued,removed = count(rows,t)
                if 10*removed>n or not issued:
                    continue
                cover = max(cover,issued)
                if 10*ok>=9*issued:
                    correct = max(correct,ok)
                if 4*issued>=n:
                    best = max(best or 0,ok/issued)
                    if 10*ok>=9*issued:
                        passes.add(t)
            joint &= passes
            yield rule,ocean,len(values),len(passes),n,cover,correct,'' if best is None else f'{best:.6f}'
        print(rule,'joint passes',len(joint))


if __name__ == '__main__':
    rows = list(run(core['read'](sys.argv[1])))
    with (HERE/'frontier.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('rule ocean tested passed queries max_issued max_correct_at_precision best_precision_at_coverage'.split())
        out.writerows(rows)
