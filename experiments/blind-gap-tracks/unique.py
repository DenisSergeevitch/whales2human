"""Final post hoc diagnostic. Match sorted cuts against exhaustive assignment."""
import importlib.util
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("timing",Path(__file__).with_name('run.py'))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
post = run.source(run.EXP/'stereo_caller_label_posthoc.py',
                  '83014911c77ec0bd382ba690b45c0f65700449d8ae320a3332edeef514a5b502')


def cuts(t, delays):
    if len(t) != len(delays) or any(x is None for x in delays.values()):
        return None
    values = np.array([delays[x] for x in t])
    order = np.argsort(values)
    result = {}
    for k in range(3,len(t)-2):
        gap = values[order[k]]-values[order[k-1]]
        if gap <= 4:
            continue
        x = run.canon(tuple(int(j in order[:k]) for j in range(len(t))))
        if t[x.index(1)]-t[0] < 150000:
            result[x] = gap
    # Cross-check against all competing words with no ordered-cut assumption.
    w = run.words(len(t))[0]
    a,b = [np.where(w == j,values,np.nan) for j in (0,1)]
    delta = np.maximum(np.nanmin(a,1)-np.nanmax(b,1), np.nanmin(b,1)-np.nanmax(a,1))
    near = np.array(t)[np.argmax(w,axis=1)]-t[0] < 150000
    assert set(result) == {tuple(v) for v in w[(delta>4) & near]}
    return result


def display(q):
    if q is None:
        return 'missing'
    return ','.join(f'{run.fmt(w)}@{d:.3f}' for w,d in q.items()) or 'none'


def main(d):
    post.S.verify(d)
    rows, _, delays = post.setup(d)
    accepted = post.accepted_clicks(rows,d,delays,m2=True)
    entries = run.attempts(run.near(run.s19(d/run.CSV)[0])[2])
    print('wearer other supplied M1@us M2@us commonUnique match clears6')
    agree, correct, robust, robust_correct = [], [], [], []
    available = [0,0]
    clips = {c["line"]:num for num,c in post.S.join_clips(rows)}
    for a,b,t,h,_,reason in entries:
        if reason or not {a.line,b.line} <= accepted.keys():
            continue
        clicks = accepted[a.line]+accepted[b.line]
        u,v = [cuts(t,{round(x[0]*1e6):x[j] for x in clicks}) for j in (1,2)]
        available[0] += u is not None
        available[1] += v is not None
        key = (a.line,b.line)
        if u and v and len(u)==len(v)==1 and u.keys() == v.keys():
            word, = u
            agree.append(key)
            if word == h:
                correct.append(key)
            else:
                # Locator added after observing a disagreement. No label is changed.
                print("post hoc: discordant union, order, line, within-line mark, clip, M1, M2")
                lookup = sorted((t0,line,j,d1,d2) for line in key
                                for j,(t0,d1,d2) in enumerate(accepted[line],1))
                for k,(_,line,j,d1,d2) in enumerate(lookup):
                    print(k+1,line,j,clips[line],f"{d1:.3f}",f"{d2:.3f}",
                          "differs" if h[k]!=word[k] else "same")
                print("preceding gap (ms) at each disagreement",
                      [round((lookup[k][0]-lookup[k-1][0])*1000,4)
                       for k in range(1,len(t)) if h[k]!=word[k]])
            if min(u[word],v[word]) > 6:
                robust.append(key)
                if word == h:
                    robust_correct.append(key)
        print(*key,run.fmt(h),display(u),display(v),key in agree,
              key in correct if key in agree else '-',key in robust)
    print('complete M1 M2, same unique, match, clears6, matches at 6',
          *available,len(agree),len(correct),len(robust),len(robust_correct))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
