"""Reconstruct T-403 follow-up. Python 3.12 + NumPy. See obs403-plan.md."""
import ast
import random
import csv
import hashlib
import sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import size_reply as sr
import size_reply_check as alt
from obs403_bounds import mh_weights, report
from obs403_views import diagnose

DIALOGUE = 'S01/sperm-whale-dialogues.csv'
INDEX = 'recipient/wham.csv'
SHA = {DIALOGUE:'1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
       INDEX:'174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0',
       'size_reply.py':'247c007e174857a18654bcadebbd70a791ffe63ff022db0e64f850b5f2b91614',
       'size_reply_check.py':'890ff392642ec01f85fa5564c89d8a2efaca661e5e456dfd97ab58a17f5e627c',
       'recipient/windows.csv':'71ebb24a1c571dc862165ef97cfc51cf1e87cfc851c9f083cb22efc680253c2a',
       'recipient/blind-cuts.csv':'1d9f3528c4d92d56a4774cc4fb5c5a99a096e601a9ae340085d6822b8845bc5d',
       'recipient/forecast.py':'119e4992fb8ddf215845fb017f2bca5443b226510ec2c9916ad2a5fba516bae7',
       **sr.SHA}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return dict(enumerate(csv.DictReader(f), 2))


def ids(seq):
    return ' '.join(map(str,sorted(seq)))


def union(blocks):
    out = []
    for a,b in sorted(blocks):
        if b <= a:
            continue
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0],max(b,out[-1][1]))
        else:
            out.append((a,b))
    return out


def length(blocks):
    return round(sum(b-a for a,b in union(blocks)), 9)


def parts(t,h,clips):
    """Split the requested time at edges. WAV intervals use [start,end)."""
    clips = [(a,b,i) for a,b,i in clips if a < h and b > t]
    cuts = sorted({t,h} | {v for a,b,_ in clips for v in (a,b) if t < v < h})
    for a,b in zip(cuts,cuts[1:]):
        yield a,b,[i for l,r,i in clips if l <= a and r >= b]


def evidence(t,h,m):
    """Fail closed. All positive masks are required even on marked positives.

    No recorder log, calibrated quality or completed review mask accompanies
    these pinned rows. Keep lack of negative flags distinct from usable time.
    """
    def covers(key):
        return any(a <= t and h < b for a,b in union(m.get(key, [])))
    def hit(key):
        return any(a <= h and b > t for a,b in m.get(key, []))
    issues = dict(gap=hit('dropout'), file_end=any(t < x <= h for x in m.get('ends', [])),
                  bad_quality=hit('poor'), incomplete_review=hit('unreviewed'))
    good = [covers(k) for k in ['samples','quality','review']]
    return dict(**{k:'documented' if v else 'unknown' for k,v in issues.items()},
                continuity='verified' if good[0] and not (issues['gap'] or issues['file_end']) else 'unknown',
                quality_verified=int(good[1]), review_verified=int(good[2]),
                certified=int(all(good) and not any(issues.values())))


def placements(raw, emit):
    """#748's sequence hypothesis and #2's published placements, never pooled."""
    first = {}
    for i in range(2,220):
        assert raw[i]['Tag'] == 'sw061b'
        first.setdefault(raw[i]['REC'],i)
    order = sorted(range(2,220),key=lambda i:(first[raw[i]['REC']],int(raw[i]['Whale']),i))
    files = [c for c in range(1204,1423) if c != 1390]
    idx = {int(r['clip']):r for r in read(HERE/INDEX).values()}
    assert len(idx) == 47 and idx.keys() <= set(files)
    data = defaultdict(list)
    comparisons, inferred = [], []
    for i,c in zip(order,files,strict=True):
        r = raw[i]
        a = round(float(r['TsTo'])-.5,9)
        b = round(a+1+float(r['Duration']),9)
        data['nominal',r['Tag']].append((a,b,c))
        inferred.append(dict(scenario='nominal', tag=r['Tag'], rec=r['REC'], wav=c,
                             s19a_line=i, start_s=a, end_exclusive_s=b))
        if c in idx:
            s = idx[c]
            assert 'sw'+s['tag'] == r['Tag']
            l,h = float(s['start_s']),float(s['end_s'])
            data['indexed',r['Tag']].append((l,h,c))
            inferred.append(dict(scenario='indexed', tag=r['Tag'], rec=r['REC'], wav=c,
                                 s19a_line=i, start_s=l, end_exclusive_s=h))
            comparisons.append(dict(wav=c, s19a_line=i, delta_start_us=round((l-a)*1e6,4),
                                    delta_end_us=round((h-b)*1e6,4)))
    emit('inferred_ranges',inferred)
    emit('crop_check', comparisons)
    return data


def replay(root,emit):
    rows, day = sr.load(root)
    sr.flag_duplicates(rows, day)
    view = defaultdict(list)
    for x in rows:
        x.date = day[x.tag]
        view[x.tag,x.rec].append(x)
    events = [e for s in view.values() for e in sr.build(s)]
    for e in events:
        e["date"] = e["c"].date
    check = alt.load(str(root))
    alt.flag_duplicates(check)
    alt_events = alt.build_cases(check)
    parent = {e['c'].row:(e['reason'] or ('larger' if e['big'] else 'smaller'),
                            None if e['reason'] else ('unknown' if e['y'] is None else e['y']))
              for e in events}
    assert len(parent) == 2510 and parent == {e['c'].row:(e['label'],e['y']) for e in alt_events}
    dev = [e for e in events if e['c'].date in sr.DEV]
    emit('dispositions', [dict(date=e['c'].date, tag=e['c'].tag, cue=e['c'].row,
                               decision=parent[e['c'].row][0], y=parent[e['c'].row][1]) for e in dev])
    keep = [e for e in dev if not e['reason']]
    known = [e for e in keep if e['y'] is not None]
    assert (len(dev),len(keep),len(known)) == (1876,272,267)
    assert Counter((e['big'],e['y']) for e in known) == {(1,1):11,(1,0):30,(0,1):94,(0,0):132}
    print('parent', len(parent),'agree. Published MH',sr.mh_groups(sr.by_tag(known).values()))
    return [x for x in rows if x.date in sr.DEV], keep, view


def crosswalk(rows,dialogue):
    by_time, by_rec = defaultdict(list),defaultdict(list)
    for i,r in dialogue.items():
        t = float(r['TsTo'])
        by_time[r['REC'][:6],t].append(i)
        by_rec[r['REC']].append((i,t,r['Whale']))
    groups = defaultdict(list)
    for c in rows:
        c.refs = by_time[c.tag,c.start]
        sections = {dialogue[j]['REC'] for j in c.refs}
        if len(sections) != 1:
            raise ValueError(f'Unresolved REC at {c.row}')
        c.section = sections.pop()
        groups[c.tag,c.section].append(c)
    return groups,by_rec


def audit(rows, keep, view, dialogue, clips, emit):
    groups,other = crosswalk(rows,dialogue)
    broad = read(HERE/'recipient/windows.csv').values()
    jobs = read(HERE/'recipient/blind-cuts.csv').values()
    tree = ast.parse((HERE/'recipient/forecast.py').read_text(encoding='utf-8'))
    release, = [ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                and getattr(n.targets[0],'id','') == 'RELEASE']
    parts_out,windows = [],[]
    # Evidence inventory for the fixed analysis. Neither tag marks nor crops
    # are recorder/quality/review masks. See accompanying evidence ledger.
    masks = {key:{} for key in groups}
    for e in keep:
        c = e['c']
        t = round(e['t0'],9)
        h = round(t+3,9)
        key = (c.tag,c.section)
        stream = view[c.tag,c.rec]
        inside = [x for x in stream if t < x.start <= h]
        later = [x for x in stream if h < x.start <= h+30+1e-9]
        assert all(x.section == c.section for x in inside+later)
        focal = [x.row for x in inside if x.focal == 1]
        y = 1 if focal else 0 if later else 'U'
        assert y == (e['y'] if e['y'] is not None else 'U')
        s1 = [i for i,s,w in other[c.section] if t < s <= h and w == '1']
        direct = [i for i,s,w in other[c.rec] if t < s <= h and w == '1']
        s1_later = any(h < s <= h+30 and w for i,s,w in other[c.section])
        a = dict(date=c.date, tag=c.tag, rec=c.rec, section=c.section, cue=c.row,
                 arm='H' if e['big'] else 'L', t=t, end=h, y=y, prior=e['w'].row,
                 focal=ids(focal), other_starts=ids(x.row for x in inside if x.focal != 1),
                 incomplete_starts=ids(x.row for x in inside if not x.complete),
                 next_after_s=round(e['next_gap'],9) if e['next_gap'] is not None else '',
                 backup_row=min(later,key=lambda x:x.start).row if later else '',
                 S01_cue=ids(c.refs), count_agrees=int(any(int(dialogue[i]['nClicks'])==c.n for i in c.refs)),
                 S01_literal=ids(direct), S01_wearer=ids(s1), S01_status=1 if s1 else 0 if s1_later else 'U',
                 **evidence(t,h,masks[key]))
        stop = release.get(c.tag[2:])
        a['release_buffer_s'] = stop-30 if stop else ''
        a['after_buffer'] = int(h >= stop-30) if stop else 'NA'
        a['proposed_windows'] = ids(r['window_id'] for r in broad if c.tag=='sw'+r['tag']
                                    and t < float(r['end_seconds_exclusive']) and h > float(r['start_seconds']))
        a['pending_jobs'] = ids(r['clip_id'] for r in jobs if c.tag=='sw'+r['tag']
                                and t < float(r['end_s_exclusive']) and h > float(r['start_s']))
        for kind in ('indexed','nominal'):
            z = list(parts(t,h,clips[kind,c.tag]))
            for l,r,fs in z:
                parts_out.append(dict(cue=c.row, tag=c.tag, section=c.section, scenario=kind,
                                      start_s=l,end_s=r,wavs=ids(fs),
                                      evidence='inferred crop' if fs else 'unlocated',
                                      continuity=a['continuity'], certified=a['certified']))
            a[kind+'_internal_hole'] = int(any(not fs and l > t and r < h for l,r,fs in z))
            a[kind+'_s'] = length((l,r) for l,r,fs in z if fs)
            a[kind+'_wavs'] = ids({i for _,_,fs in z for i in fs})
            a[kind+'_end_inside'] = int(any(t < b <= h for _,b,_ in clips[kind,c.tag]))
            a[kind+'_full'] = int(all(fs for _,_,fs in z) and any(l <= h < r for l,r,_ in clips[kind,c.tag]))
        windows.append(a)
    emit('windows', windows)
    reasons = {
        74:'Half-second crop tail despite prompt later mark',
        203:'Two indexed clips leave an internal hole',
        217:'Nominal partial coverage despite a mark 22 ms after horizon',
        456:'65 s to next mark after deadline',
        1176:'760 s to next mark after deadline',
        1507:'No later start in REC, no documented file end',
        1390:'Paired support fails across a REC change',
        460:'Higher window overlaps lower 461',
        461:'Lower window overlaps higher 460',
        955:'Two S01 rows at one clock instant',
        181:'Positive start with incomplete click intervals',
        3323:'Positive after suspected tag release',
        3276:'Negative after suspected tag release',
    }
    emit('counterexamples',[dict(reason=reasons[r['cue']],**r) for r in windows if r['cue'] in reasons])
    emit('intervals', parts_out)
    # One blinded job per original window, retaining all controls. Operator
    # prepares clips with context and keeps the mapping away from raters.
    queue = windows.copy()
    random.Random(40320261221).shuffle(queue)
    jobs,blank = [], []
    for i,r in enumerate(queue,1):
        job = f'W{i:03}'
        jobs.append(dict(job=job,tag=r['tag'],section=r['section'],cue=r['cue'],
                         cut_start_s=round(r['t']-5,9),cut_end_s=round(r['end']+5,9)))
        blank.append(dict(job=job,status='PENDING',dropout='',file_edge='',poor_audio='',
                          complete_review='',wearer_onsets_s='',disputed_onsets_s='',notes=''))
    emit('operator',jobs)
    emit('rater',blank)
    emit('recordings', [dict(date=v[0].date,tag=k[0],section=k[1],rec=v[0].rec, marks=len(v),
                             first_mark_s=min(x.start for x in v), last_mark_s=max(x.start for x in v),
                             targets=len(z),negative=sum(r['y']==0 for r in z),
                             target_union_s=length((r['t'],r['end']) for r in z),
                             indexed_union_s=length((r['start_s'],r['end_s']) for r in parts_out
                                                    if r['section']==k[1] and r['scenario']=='indexed' and r['wavs']),
                             nominal_union_s=length((r['start_s'],r['end_s']) for r in parts_out
                                                    if r['section']==k[1] and r['scenario']=='nominal' and r['wavs']),
                             verified=sum(r['certified'] for r in z),
                             gap_log='unavailable',recorder_eof='unavailable',signal_qc='unavailable',
                             review_mask='unavailable')
                        for k,v in sorted(groups.items())
                        for z in [[r for r in windows if (r['tag'],r['section']) == k]]])
    return windows


def summary(windows,emit):
    def score(label,z):
        w = mh_weights(z)
        yes = [r for r in z if r['y']==1]
        hi,lo = [[r for r in z if r['arm']==g] for g in ('H','L')]
        return dict(group=label,n=len(z),H_n=len(hi),H_yes=sum(r['arm']=='H' for r in yes),
                    L_n=len(lo),L_yes=sum(r['arm']=='L' for r in yes),
                    MH=float(sum(w[r['cue']] for r in yes)) if w else 'NA',
                    negative=sum(r['y']==0 for r in z),verified=sum(r['certified'] for r in z))
    known = [r for r in windows if r['y']!='U']
    restored = [dict(r,y=0) if r['y']=='U' else r for r in windows
                if r['y']!='U' or r['next_after_s']!='']
    checks = [score('published',known),score('any_later',restored),
              score('certified',[r for r in windows if r['certified']]),
              score('omit warning',[r for r in known if r['after_buffer']!=1])]
    for key,values in [('date',sr.DEV),('tag',sorted({r['tag'] for r in windows}))]:
        for v in values:
            checks.append(score(v,[r for r in known if r[key]==v]))
            checks.append(score('omit '+v,[r for r in known if r[key]!=v]))
    emit('groups',checks)
    totals = []
    for y in (0,1,'U','all'):
        z = [r for r in windows if y=='all' or r['y']==y]
        def distinct(rs):
            return sum(length((r['t'],r['end']) for r in block)
                       for _,block in groupby(sorted(rs,key=lambda x:x['section']),key=lambda x:x['section']))
        for kind in ('indexed','nominal'):
            seconds = [r[kind+'_s'] for r in z]
            totals.append(dict(y=y,scenario=kind,n=len(z),any_s=sum(x>0 for x in seconds),
                               full=sum(r[kind+'_full'] for r in z),
                               clip_end_inside=sum(r[kind+'_end_inside'] for r in z),
                               sum_intersections_s=round(sum(seconds),9),
                               window_s=3*len(z),distinct_window_s=round(distinct(z),9),
                               certified=sum(r['certified'] for r in z)))
    emit('coverage',totals)
    neg = [r for r in windows if r['y']==0]
    assert len(neg)==162 and all(not r['certified'] for r in windows)
    print('S01 literal missing positives',sum(not r['S01_literal'] and r['y']==1 for r in windows),
          'after section match, all status differences',sum(r['S01_status']!=r['y'] for r in windows))
    print('negative windows with other marks',sum(bool(r['other_starts']) for r in neg))
    print('certified',sum(r['certified'] for r in neg),'of',len(neg),'restricted rate NA')


def main(root,out):
    out.mkdir(parents=True,exist_ok=True)
    def emit(name,rows):
        with (out/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    for rel,expected in SHA.items():
        path = (root if rel in (DIALOGUE,sr.S01,sr.S19A) else HERE)/rel
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise SystemExit('Version mismatch '+rel)
    rows,cases,view = replay(root,emit)
    clips = placements(read(root/sr.S19A),emit)
    windows = audit(rows,cases,view,read(root/DIALOGUE),clips,emit)
    summary(windows,emit)
    report(windows,emit)
    diagnose(rows,cases,emit)


if __name__=='__main__':
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit('python3 -I experiments/obs403.py DATA_ROOT OUTPUT_DIR')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
