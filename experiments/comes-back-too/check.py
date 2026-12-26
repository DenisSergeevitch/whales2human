"""Second count, written from the rules of plan.md without the first program: near and far shares only.
   python3 -I check.py FILE      (standard library only)"""
import sys, json, datetime as dt
from math import cos, radians, hypot
from collections import defaultdict

def label(remark):
    r = remark.lower()
    if 'steiner' in r: return 1
    if 'rita.ferreira' in r: return 2
    if 'quaresma' in r: return 3
    if 'filipa' in r: return 4
    if 'ines clara' in r: return 5
    if 'dbuac' in r: return 6
    return 7 if 'no remarks' in r else 8

photos = []
for line in open(sys.argv[1]):
    row = json.loads(line); text = row['occurrenceRemarks'] or ''; cut = text.find('{')
    try: info = json.loads(text[cut:], strict=False) if cut >= 0 else {}
    except ValueError:                       # a remark with loose quotation marks
        part = text.split('"organism_id":"')[1].split('"')[0]; info = dict(organism_id=part, occurrence_remarks=text.split('"occurrence_remarks":"')[-1])
    name, la, lo = info.get('organism_id'), row['decimalLatitude'], row['decimalLongitude']
    if not name or name == '(unknown)' or la is None or la < 36 or la > 40.5 or lo < -32 or lo > -24: continue
    when = row['eventDate']
    photos.append(dict(w=name, day=dt.date.fromisoformat(when[:10]), t=dt.datetime.fromisoformat(when[:19]) if len(when) > 10 else None,
                       la=la, lo=lo, src=label(info.get('occurrence_remarks') or ''), isl=sum(lo <= x for x in (-26.4, -27.7, -29.5))))
place_days = defaultdict(set); seen = defaultdict(set); work = defaultdict(set)
for p in photos: place_days[p['la'], p['lo']].add(p['day']); seen[p['w']].add(p['day']); work[p['src'], p['isl']].add(p['day'])
by = defaultdict(lambda: defaultdict(list))
for p in photos:
    if p['t'] and len(place_days[p['la'], p['lo']]) < 2: by[p['day']][p['w']].append(p)
def km(p, q): return 111.2*hypot(p['la']-q['la'], (p['lo']-q['lo'])*cos(radians((p['la']+q['la'])/2)))
def relation(P, Q):
    if not {p['src'] for p in P} & {q['src'] for q in Q}: return None
    if any(abs((p['t']-q['t']).total_seconds()) <= 1800 and km(p, q) <= 3 for p in P for q in Q): return 'near'
    if {p['isl'] for p in P} == {q['isl'] for q in Q} and min(km(p, q) for p in P for q in Q) >= 8: return 'far'
mean = lambda v: sum(v)/len(v)
for lab, lo, hi in (('days', 1, 14), ('months', 15, 250), ('years', 251, 10**6)):
    for away in (0, 1, 2):                   # 0 all later days, 1 only with A 8 km or more away, 2 beyond B's own rate
        num = [0, 0]; den = 0; cases = 0; first = set()
        for day, whales in by.items():
            later = {}
            for a in whales:
                L = [e for e in seen[a] if lo <= (e-day).days <= hi]
                if away == 1: L = [e for e in L if a in by.get(e, {}) and min(km(p, q) for p in whales[a] for q in by[e][a]) >= 8]
                if away == 2:
                    p = whales[a][0]; E = [e for e in work[p['src'], p['isl']] if lo <= (e-day).days <= hi]
                    L = [e for e in L if e in work[p['src'], p['isl']]]; other = [e for e in E if e not in seen[a]]
                    if not other: L = []
                if L: later[a] = (L, other if away == 2 else None)
            for a, (L, other) in later.items():
                sh = {'near': [], 'far': []}
                for b in whales:
                    k = relation(whales[a], whales[b]) if b != a else None
                    if k: sh[k].append(mean([e in seen[b] for e in L])-(mean([e in seen[b] for e in other]) if other else 0))
                if sh['near'] and sh['far']:
                    w = 1/len(later); den += w; cases += 1; first.add(day); num[0] += w*mean(sh['near']); num[1] += w*mean(sh['far'])
        if den: print(lab, ('all', 'A away', 'beyond own rate')[away], 'cases', cases, 'first dates', len(first), 'near %.4f far %.4f difference %+.4f' % (num[0]/den, num[1]/den, (num[0]-num[1])/den))
