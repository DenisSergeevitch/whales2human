"""Join the two previous studies and rebuild the six cuts. No records printed."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np


PINS = {
    'recordings.py':'4ecd0a31152fcb6479cd0a6f320450aa7a182af5e90d2e0d06abd1d7de2e0ad9',
    'pending.py':'9439285fb10e4e7e307050865e6e9d96e84be77cd892d56d9b21ba9441825072',
}


def arguments():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path,help='directory with S07 and S19A')
    parser.add_argument('stereo',type=Path,help='#4249 experiment directory')
    parser.add_argument('timing',type=Path,help='#4246 experiment directory')
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--stereo-root',type=Path,help='checkout with clip mapping and manifest')
    return parser.parse_args()


def readers(args):
    for directory,key in ((args.stereo,'recordings.py'),(args.timing,'pending.py')):
        if sha256((directory/key).read_bytes().replace(b'\r\n',b'\n')).hexdigest() != PINS[key]:
            raise ValueError('Check pinned reader revision')
        sys.path.insert(0,str(directory.resolve()))
    import recordings, pending
    assert Path(recordings.__file__).resolve().parent == args.stereo.resolve()
    assert Path(pending.__file__).resolve().parent == args.timing.resolve()
    return recordings,pending


def pairs(args, reader):
    """Match the restricted timing pairs to file lines without identifiers in code."""
    all_rows = reader.table(args.source, reader.SOURCE)
    selected = reader.eligible(reader.select(args,verbose=False),True,1)
    groups = defaultdict(list)
    for i,r in enumerate(all_rows,2):
        groups[tuple(r[k].strip() for k in ('Tag','REC','Bout'))].append((reader.ms(r['TsTo']),i))
    keys = defaultdict(list)
    for (view,rec,bout),block in groups.items():
        if not rec or not bout or any(t is None for t,i in block):
            continue
        block.sort()
        for (u,i),(v,j) in zip(block,block[1:]):
            a,b = all_rows[i-2],all_rows[j-2]
            if reader.number(a['Focal']) == 0 and reader.number(b['Focal']) == 1:
                keys[view,v-u,reader.ms(a['ICI1']),reader.ms(b['ICI1'])].append((i,j))
    out = {}
    for p in selected:
        key, = keys[p.view,p.d,p.x,p.y]
        out[key] = p
    assert len(out) == 97
    return out


def allowed(values, slope):
    by_view = defaultdict(list)
    for p in values:
        by_view[p.view].append((p.d,2*p.D-p.d+6,p.D-2))
    for block in by_view.values():
        states = [(Q(0),False,Q(50))]
        prev = None
        for d,a,c in sorted(block):
            if a >= min(50,c) or c < 0:
                continue
            delta = slope*(d-prev) if prev is not None else Q(0)
            prev = d
            updated = []
            for l,open_left,u in states:
                high = min(Q(50),u+delta)
                left = max((Q(0),False),(l-delta,open_left))
                for edge,right in ((left,min(high,a)),(max(left,(c,True)),high)):
                    if edge <= (right,False):
                        updated.append((*edge,right))
            if not updated:
                return False
            states = updated
    return True


def timing(panel, mapped, openings, extended):
    stereo = set(x.lines for x in openings) & panel.keys()
    later = set(x.lines for x in extended)
    assert len(stereo) == 19
    assert not allowed(panel.values(),Q(0))
    def changes(k):
        switched = dict(panel)
        switched[k] = replace(panel[k], D=-panel[k].D)
        return allowed(switched.values(),Q(0))
    pivotal, = [k for k in stereo if changes(k)]
    print('timing restricted',len(panel),'stereo',len(stereo),'constant pivot among stereo',1)
    for slope in (Q(0),Q(1,10)):
        assert not allowed(panel.values(),slope)
        necessary = [k for k in panel if allowed((p for z,p in panel.items() if z != k),slope)]
        assert len(necessary) == (2 if not slope else 3)
        print('slope',slope,'essential',len(necessary),
              'two crops',sum(all(i in mapped for i in k) for k in necessary),
              'opening',len(set(necessary) & stereo),
              'thirds',len(set(necessary) & later),'including pivot',int(pivotal in necessary))
    return pivotal


@dataclass
class Extended:
    group: int
    lines: tuple
    windows: tuple
    keys: tuple
    cuts: tuple
    truth: int
    role: int


def extend(entry, byline, mapped, shifts, points, reader):
    calls = [byline[i] for i in entry.lines]
    if min(len(c.times) for c in calls) < 3:
        return 'short'
    if min(c.times[2] for c in calls) <= max(c.times[1] for c in calls):
        return 'interleaved'
    times = sorted(t for c in calls for t in c.times[:3])
    centers = [round((t-calls[0].start+reader.PAD)*reader.FS) for t in times]
    if any(v-u <= 720 for u,v in zip(centers,centers[1:])):
        return 'overlap'
    places,keys,cuts = [],[],[]
    for t,center in zip(times,centers):
        for call in calls:
            i = call.line
            offset = 0 if i == calls[0].line else shifts[calls[0].line,i]
            c = center-offset
            if c >= 360 and c+360 < len(mapped[i]):
                sig = reader.measure(mapped[i], [c], [t], points)
                if isinstance(sig,str):
                    return sig
                (cut,), (key,) = sig
                places.append((i,c))
                keys.append(key)
                cuts.append(cut)
                break
        else:
            return 'edge'
    if len(set(keys)) != len(keys):
        return 'duplicate'
    assert tuple(keys[:len(entry.keys)]) == entry.keys
    assert np.array_equal(cuts[:len(entry.cuts)],entry.cuts)
    return Extended(entry.group,entry.lines,tuple(places),tuple(keys),
                    tuple(cuts),entry.answers[0] if entry.answers else 0,calls[0].role)


def collides(a,b,shifts):
    if set(a.lines) & set(b.lines) or set(a.keys) & set(b.keys):
        return True
    for i,c in a.windows:
        for j,d in b.windows:
            if (i,j) in shifts and abs(c-d-shifts[i,j]) <= 720:
                return True
            if (j,i) in shifts and abs(c-d+shifts[j,i]) <= 720:
                return True
    return False


def prepare(args):
    reader,previous = readers(args)
    source = SimpleNamespace(data=args.data,root=args.stereo_root or args.root)
    manifest = reader.prior(source.root/'experiments/stereo-caller-label.sha256',reader.MANIFEST)
    name, = [ln.split()[1] for ln in manifest.splitlines() if ln.endswith('.csv')]
    args.source = args.data/name
    panel = pairs(args,previous)
    openings,isolated,_ = reader.assemble(source)
    assert (len(openings),len(isolated)) == (22,98)
    rows,mapped = reader.read(source)
    shifts = reader.overlaps(rows,mapped)
    points = sorted(t for call in rows for t in call.times)
    byline = {x.line:x for x in rows}
    kept = []
    def extra(label,entries):
        tally = Counter()
        out = []
        for sample in entries:
            x = extend(sample,byline,mapped,shifts,points,reader)
            if isinstance(x,str):
                tally[x] += 1
            elif any(collides(x,z,shifts) for z in kept):
                tally['repeat'] += 1
            else:
                kept.append(x)
                out.append(x)
        print(label,len(out),'blocks',len({x.group for x in out}),'excluded',sorted(tally.items()))
        return out
    actual = extra('thirds',openings)
    references = extra('training triples',isolated)
    assert (len(actual),len(references)) == (15,97)
    pivot = timing(panel, mapped, openings, actual)
    print('pivot eligible',int(any(x.lines == pivot for x in actual)))
    controls = []
    blocks = sorted({x.group for x in references})
    for g in blocks:
        def role(r):
            return sorted([x for x in references if x.group == g and x.role == r],
                          key=lambda x: byline[x.lines[0]].start)
        controls.extend(zip(role(0),role(1)))
    print('pseudo-openings',len(controls),'blocks',len({a.group for a,b in controls}))
    assert len(controls) == 33 and len({a.group for a,b in controls}) == 5
    return references,controls,actual,pivot


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    prepare(arguments())
