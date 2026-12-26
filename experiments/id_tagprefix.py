"""Score frozen paired tag offers by strict worksheet matches."""
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_tagprefix_freeze import read,write,tag,here,budget

labels = ('nonmixed','missing','unbalanced','wrong','exact')


def annotations(path,grid):
    """Reconstruct sw061b locally, using original row order on time ties."""
    cells = defaultdict(list)
    for row in read(path,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        if row['Tag']!='sw061b':
            continue
        flag = int(float(row['Focal']))
        assert flag in (0,1) and flag==int(row['Whale']=='1')
        time = float(row['TsTo'])
        for i in range(min(41,int(float(row['nClicks'])))):
            if i:
                delta = float(row[f'ICI{i}'] or 0)
                if delta<=0:
                    break
                time += delta
            second,offset = divmod(round(time*120000),120000)
            cells[second].append((offset,str(flag)))
    targets,roles = {},{}
    for r in grid:
        s = int(r['second'])
        pairs = sorted(cells[s],key=lambda pair:pair[0])
        assert len(pairs)==int(r['entries'])
        targets[s] = [p for p,f in pairs]
        flags = [f for p,f in pairs]
        if len(set(flags))==2:
            roles[s] = flags
    assert len(targets)==139 and len(roles)==66
    return targets,roles


def score(tagfile,worksheet):
    rows = read(budget,'0aec2f8f5c7b7b51fdf5e13abf9de24d3fe4ef2f95f62b309ef083ad70abea36')
    grid = tag(tagfile)
    marks,roles = annotations(worksheet,grid)
    audio = {(r['second'],r['channel']):r for r in grid}
    for r in rows:
        key = r['second'],r['channel']
        data = audio[key]
        second = int(key[0])
        targets = marks[second]
        p = list(map(int,data['picks'].split()))
        j = int(r['rank4'])
        flags = roles.get(second,[])
        ties = missing = 0
        matches = []
        for i in [0,1,j-2,j-1]:
            d = [abs(p[i]-t) for t in targets]
            if min(d)>240:
                missing+=1
                matches.append(None)
            elif d.count(min(d))>1:
                ties+=1
                matches.append(None)
            else:
                matches.append(d.index(min(d)))
        valid = [i for i in matches if i is not None]
        assert len(set(valid))==len(valid)
        pair = ''.join(flags[i] if flags and i is not None else '?' for i in matches)
        if not flags:
            label = 'nonmixed'
        elif len(valid)<4:
            label = 'missing'
        elif pair.count('0')!=2:
            label = 'unbalanced'
        elif pair in ('0011','1100'):
            label = 'exact'
        else:
            label = 'wrong'
        yield dict(r,k=data['gap'],clip=data['clip'],unmatched=missing,ties=ties,
                   possible=int(min(flags.count('0'),flags.count('1'))>=2),pattern=pair,label=label)


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['channel'],r['omit'],r['method']].append(r)
    for (c,o,m),sub in groups.items():
        total = int(sub[0]['grid'])
        all_exact = sum(r['label']=='exact' for r in sub)
        for policy in ('all','top20'):
            shown = [r for r in sub if r['keep']=='1' or policy=='all']
            assert len(shown)>=20
            counts = {k:sum(r['label']==k for r in shown) for k in labels}
            yield dict(channel=c,omit=o,method=m,policy=policy,grid=total,eligible=len(sub),
                       shown=len(shown),refused=total-len(shown),possible=sum(r['possible'] for r in shown),
                       unmatched=sum(r['unmatched'] for r in shown),ties=sum(r['ties'] for r in shown),
                       **counts,balanced=counts['exact']+counts['wrong'],
                       unsupported=len(shown)-counts['exact'],missed_exact=all_exact-counts['exact'],
                       expected=all_exact*len(shown)/len(sub))


if __name__=='__main__':
    rows = list(score(*map(Path,sys.argv[1:])))
    write(here/'id-tagprefix-decisions.csv',rows)
    write(here/'id-tagprefix-summary.csv',list(summary(rows)))
