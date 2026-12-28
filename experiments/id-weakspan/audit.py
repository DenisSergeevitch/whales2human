"""Rebuild held mixtures and condition additions on one-sided isolated support."""
from collections import Counter
from pathlib import Path
import sys
import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'weaker-arrivals'), str(ROOT/'adeon')]
import held
import score
import lander


def pack(starts):
    next_free = count = 0
    for start in sorted(starts):
        if start >= next_free:
            count += 1
            next_free = start+6
    return count


def replay(rows, expected, db, tables, audio, meta):
    cal = score.calibration(lander,meta[rows[0]['station']])
    x,y = [score.read(r,audio) for r in rows]
    isolated = [score.hear(lander,wave,cal) for wave in (x,y)]
    gain = np.sqrt(isolated[0][1]/isolated[1][1])
    mixed = ((x.astype(float)+gain*y.astype(float))/(1+gain)).astype('f4')
    strong = score.hear(lander,mixed,cal)[0]
    pool = score.candidates(strong,score.hear(lander,mixed,cal,True)[0])
    allowed = score.separate(strong,pool,False)
    recent = score.recent(strong,pool) & allowed
    level = score.loudest(np.where(allowed,pool.level,-np.inf),recent.sum())
    selected = {'recent_past':recent,'loud_past':level}
    supported = [score.matches(pool,solo[0]) for solo in isolated]
    counts = Counter()
    for name, mask in selected.items():
        counts[name+'_n'] = int(mask.sum())
        counts[name] = int((mask & (supported[0]|supported[1])).sum())
        counts[name+'_both'] = int((mask & supported[0] & supported[1]).sum())
    per_clip = []
    for i, row in enumerate(rows):
        ref,idx = score.anchors(db,tables,row,isolated[i][0])
        base = score.sets(ref,idx,strong)[1]
        counts['histories'] += len(idx)
        counts['clean'] += int(base.sum())
        counts['packed'] += pack(idx[base,0])
        detail = [int(base.sum()),pack(idx[base,0])]
        exclusive = supported[i] & ~supported[1-i]
        for name, mask in selected.items():
            counts[name+'_exclusive'] += int((mask & exclusive).sum())
            full = None
            for suffix, use in [('',mask),('_side',mask & exclusive)]:
                label = name+suffix
                clean = score.sets(ref,idx,score.add(strong,pool,use))[1]
                detail.extend([int(clean.sum()),pack(idx[clean,0])])
                counts[label+'_clean'] += int(clean.sum())
                counts[label+'_pack'] += pack(idx[clean,0])
                counts[label+'_restored'] += int((clean & ~base).sum())
                counts[label+'_spoiled'] += int((base & ~clean).sum())
                if full is None:
                    full = clean
                else:
                    counts[name+'_gained'] += int((clean & ~full).sum())
                    counts[name+'_lost'] += int((full & ~clean).sum())
        per_clip.append(detail)
    assert int(expected['id'])==int(rows[0]['pair'])
    keys = ['histories','clean']
    for name in selected:
        assert counts[name+'_exclusive'] + counts[name+'_both'] == counts[name]
        keys += [name+s for s in ('','_n','_restored','_spoiled')]
    assert all(int(expected[k])==counts[k] for k in keys)
    return counts,per_clip


def main(tables,audio):
    clips = held.held(tables,audio)
    expected = score.rows(ROOT/'weaker-arrivals/held-results.csv')
    meta = {r['recorder']:r for r in score.rows(ROOT/'whale-minutes/recorders.csv')}
    with duckdb.connect(config={'threads':1}) as db:
        data = [replay(clips[2*i:2*i+2],expected[i],db,tables,audio,meta) for i in range(6)]
    data,details = zip(*data)
    data = list(data)
    print('pair method eligible base_clean base_pack added both exclusive full_clean full_pack',
          'side_clean side_pack side_restored side_spoiled gained_vs_full lost_vs_full')
    for pair,c in zip([1,2,3,4,5,6,'all'],data+[sum(data,Counter())]):
        for name in ('recent_past','loud_past'):
            print(pair,name,c['histories'],c['clean'],c['packed'],
                  *(c[name+s] for s in ('_n','_both','_exclusive','_clean','_pack','_side_clean',
                    '_side_pack','_side_restored','_side_spoiled','_gained','_lost')))


    print('pair side base_clean base_pack recent_clean recent_pack recent_side_clean',
          'recent_side_pack level_clean level_pack level_side_clean level_side_pack')
    for i, group in enumerate(details,1):
        for side, detail in zip('AB',group,strict=True):
            print(i,side,*detail)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
