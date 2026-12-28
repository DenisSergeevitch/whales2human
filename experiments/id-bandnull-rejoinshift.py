"""One fixed late receiver offset on identical noisy synthetic trajectories."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def score(directory):
    path = directory/'id-centre-rejoinnoise.py'
    if sha256(path.read_bytes()).hexdigest()!='548e84480a1e5d6905bd827fc970cb47beddac94d64e1eb4abeac40529a7d427':
        raise ValueError('Expected #3398 id-centre-rejoinnoise.py')
    noise = runpy.run_path(str(path))
    turn,g,mid = noise['load'](directory)
    cuts = noise['cutoffs'](turn,g,mid)
    stats = defaultdict(Counter)
    for run,index,pre,post in noise['scenes'](g,True):
        for ch in range(4):
            shifted = {k:v.copy() for k,v in post.items()}
            if ch:
                for k,v in shifted.items():
                    v[:,ch] += .001
                    expected = np.zeros(3)
                    expected[ch-1] = .001
                    assert np.array_equal(v[:,0],post[k][:,0])
                    assert np.max(abs(mid['midpoint'](v)-mid['midpoint'](post[k])-expected))<1e-12
            matrices = mid['costs'](turn,pre,shifted)
            scene = {m:mid['totals'](turn['evaluate'](c,cuts[m])['both']) for m,c in matrices.items()}
            if not ch:
                baseline = scene
            for method,c in scene.items():
                for panel in (run,'all'):
                    s = stats[ch,panel,method]
                    s.update(c)
                    for key in ('intact_wrong','turn_errors','all_errors'):
                        change = c[key]-baseline[method][key]
                        s[key+'_delta'] += change
                        for direction,flag in [('fewer',change<0),('same',change==0),('more',change>0)]:
                            s[key+'_'+direction] += int(flag)
    for (ch,run,method),s in sorted(stats.items(), key=lambda item: tuple(map(str,item[0]))):
        assert s['scenes']==(93 if run=='all' else 31)
        for key in ('intact_wrong','turn_errors','all_errors'):
            assert sum(s[key+'_'+d] for d in ('fewer','same','more'))==s['scenes']
            assert s[key]-stats[0,run,method][key]==s[key+'_delta']
        yield dict(step_receiver=ch or 'none',run=run,method=method,cutoff_seconds=format(cuts[method],'.9g'),**s)


if __name__=='__main__':
    out = list(score(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
