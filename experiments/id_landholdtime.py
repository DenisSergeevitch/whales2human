"""Use subsequent click timing to audit frozen cross-day BLE rankings."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def checked(name, digest):
    path = HERE/name
    assert sha256(path.read_bytes()).hexdigest() == digest
    return path


def freeze(root):
    m = runpy.run_path(str(checked('id_landbeam.py',
        'e384f3102d9e352fe563eecdd416f6c3d1b91981cc0e95c63de0bcc6ed263a5c')))
    raw = (root/'roster.json').read_bytes()
    assert m['check_roster'](raw) == m['DIGEST']
    rows = json.loads(raw)
    tests = m['score'](rows)
    assert len(tests) == len({q['a'] for q in tests}) == len({q['b'] for q in tests}) == 102
    index = {(r['a'],r['b'],r['t'],r['i']): r for r in rows}
    with checked('id-landcal.csv','05fd3e46ee15c0cd0fc50221d98f61440fa4d3bef20d9e6edf0793b797fcc285').open() as f:
        nested = {r['day']:r for r in csv.DictReader(f) if r['cutoff_deg']}
    with (HERE/'id-landbeam-summary.csv').open() as f:
        fixed = {r['day']:r for r in csv.DictReader(f) if r['scope']=='held'}
    for day in sorted(nested):
        group = [q for q in tests if q['day']==day]
        exclude = {r[k] for r in rows if r['day']==day for k in ('a','b')}
        rotation = m['fit']([r for r in rows if exclude.isdisjoint([r['a'],r['b']])])
        for q in group:
            assert not (q['tied'] or q['hidden_tied'] or q['unsupported'])
            r = index[q['a'],q['b'],q['t'],q['i']]
            q['x'], q['ys'] = r['x'], r['ys']
            distances = np.degrees(np.arccos(np.clip(
                m['unit'](r['ys']) @ (rotation @ m['unit'](r['x'])), -1, 1)))
            assert np.argmin(distances)==q['top']
            distances[q['j']] = np.inf
            q['backup'] = int(np.argmin(distances))
            assert abs(min(distances)-q['backup_deg']) < 1e-10
        for gate, table, column, size in [('fixed',fixed,'hit','pairs'),('nested',nested,'correct','queries')]:
            cut = 15 if gate=='fixed' else float(table[day]['cutoff_deg'])
            for q in group:
                q[gate] = ('held' if q['min_deg']>cut else 'correct' if q['ranked'] else 'wrong')
                q[gate+'_sub'] = q['backup_deg'] <= cut
            for key, value in [(size,len(group)),('substitute',sum(q[gate+'_sub'] for q in group)),
                               *((field,sum(q[gate]==label for q in group)) for field,label in
                                 [(column,'correct'),('wrong','wrong'),('held','held')])]:
                assert int(table[day][key]) == value
    return tests


def assign(t, directions, axes):
    angles = np.degrees(np.arccos(np.clip(directions @ axes.T, -1, 1)))
    nearest = np.argmin(angles,axis=1)
    accept = angles.min(axis=1)<=3
    if len(axes)>1:
        accept &= np.diff(np.sort(angles,axis=1)[:,:2],axis=1)[:,0]>1e-10
    by_axis = []
    for i in range(len(axes)):
        times = t[accept & (nearest==i)]
        by_axis.append(times[:1] if len(times)<2 else times[np.r_[True,np.diff(times)>120000]])
    return by_axis


def replay(root):
    tests = freeze(root)
    m = runpy.run_path(str(checked('id_bandnull_approach.py',
        '77d446ce5287364fba6fda64de843e752c6438001fb386e19b82fcf59eeb111d')))
    windows = {(a,b,t):(x,y) for t,a,x,b,y in m['windows']()}
    for q in tests:
        devices = [(m['A'],q['a']), (m['B'],q['b'])]
        offsets = windows[q['a'],q['b'],q['t']]
        early = [m['groups'](*m['early'](d,f,s)) for (d,f),s in zip(devices,offsets)]
        axes = [np.array([v for v,_ in group]) for group in early]
        np.testing.assert_allclose(axes[0][q['i']],q['x'],atol=1e-8,rtol=0)
        np.testing.assert_allclose(axes[1],q['ys'],atol=1e-8,rtol=0)
        a,b = [assign(*m['early'](d,f,s+30),u) for (d,f),s,u in zip(devices,offsets,axes)]
        x = a[q['i']]
        q['a_ok'] = len(x)>=6
        q['available'] = {i for i,y in enumerate(b) if len(y)>=6}
        q['links'] = {i for i in q['available'] if q['a_ok'] and m['link'](x,b[i]) is not None}
    return tests


def summary(rows, day, gate, category, role):
    def enough(q,k):
        return q['a_ok'] and q[k] in q['available']
    def linked(q,k):
        return q[k] in q['links']
    paired = [q for q in rows if enough(q,'j') and enough(q,role)]
    return dict(day=day, gate=gate, category=category, role=role, queries=len(rows),
                low_a=sum(not q['a_ok'] for q in rows),
                low_b_after_a=sum(q['a_ok'] and q[role] not in q['available'] for q in rows),
                usable=sum(enough(q,role) for q in rows),
                links=sum(linked(q,role) for q in rows),
                sole=sum(q['links']=={q[role]} for q in rows),
                any_link=sum(bool(q['links']) for q in rows),
                paired=len(paired),
                ref_only=sum(linked(q,'j') and not linked(q,role) for q in paired),
                choice_only=sum(not linked(q,'j') and linked(q,role) for q in paired),
                both=sum(linked(q,'j') and linked(q,role) for q in paired),
                neither=sum(not q['links'].intersection({q['j'],q[role]}) for q in paired))


def audit(tests):
    for day in ['all',*sorted({q['day'] for q in tests})]:
        rows = [q for q in tests if day=='all' or q['day']==day]
        yield summary(rows,day,'shared','all','j')
        for gate in ('fixed','nested'):
            for category in ('all','correct','wrong','held'):
                pool = [q for q in rows if category=='all' or q[gate]==category]
                yield summary(pool,day,gate,category,'top')
                yield summary([q for q in pool if q[gate+'_sub']],day,gate,category,'backup')


if __name__ == '__main__':
    data = list(audit(replay(Path(sys.argv[1]))))
    with (HERE/'id-landholdtime.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
