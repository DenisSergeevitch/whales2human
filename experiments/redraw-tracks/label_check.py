"""Post-score sensitivity to Virginia night callers. See README for both input CSVs."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from screen import META,HERE,read,key,sample
from result import upper


def exclusions():
    stations=[]
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split()
        if name.startswith('whales/') or name=='days.csv':
            with (META/name).open('rb') as f:
                if file_digest(f,'sha256').hexdigest()!=digest:
                    raise ValueError(name)
            if name.startswith('whales/'):
                stations.append(Path(name).name.split('.')[0])
    days={(r['recorder'],r['day']) for r in read(META/'days.csv') if r['kind']=='sperm'}
    kept=defaultdict(list)
    broad,files,marked=set(),set(),0
    for station in stations:
        for r in read(META/'whales'/(station+'.csv.gz')):
            if not r['interval']:
                continue
            name=r['recording']
            long=float(r['interval'])>=1.4
            if long:
                broad.add((station,name))
            if station.startswith('VAC'):
                if long and float(r['low'] or 0)>=.90:
                    files.add((station,name))
                    marked+=1
                else:
                    kept[station,name[:8]].append(bool(r['pulses']))
    flagged={(s,r[:8]) for s,r in files}&days
    omitted={day for day in flagged if not kept[day] or sum(kept[day])<.15*len(kept[day])}
    print('flagged tracks and uncertain dates',marked,len(omitted))
    if (marked,len(omitted))!=(47,19):
        raise ValueError('Check the Virginia screen')
    return [('original',set(),set()),('dates',omitted,set()),('dates and flagged files',omitted,files),
            ('dates and broader file cut',omitted,broad)]


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('cases',type=Path,help='local --cases output of screen.py')
    p.add_argument('--isolated',type=Path,help='optional local --rows output of T-3823 tracks.py')
    args=p.parse_args()
    cases=read(args.cases)
    if len(cases)!=5370 or sample(cases)!=read(HERE/'draw.csv'):
        raise ValueError('Check original draw')
    fits=read(HERE/'refits.csv')
    if {key(r) for r in fits}!={key(r) for r in sample(cases)} or any(r['status']!='ok' for r in fits):
        raise ValueError('Check full refits')
    separate=read(args.isolated) if args.isolated else None
    for label,days,files in exclusions():
        def keep(row):
            name=row['recording'] if 'recording' in row else row['file']
            site=row['station']
            return (site,name[:8]) not in days and (site,name) not in files
        group=list(filter(keep,cases))
        draws=list(filter(keep,fits))
        h,m,lost=(sum(int(r[k]) for r in group) for k in ('h','candidate','lost'))
        switched=sum(r['fixed']!=r['new'] for r in draws)
        k=upper(m,len(draws),switched)
        print(label,'directions H M losses sampled switches upper count and %',
              len(group),h,m,lost,len(draws),switched,k,f'{100*k/h:.5f}')
        if separate is not None:
            tracks=list(filter(keep,separate))
            f,a,b=(sum(int(r[k]) for r in tracks) for k in ('fixed','same','moving'))
            print('T-3823 windows fixed all moving difference (pp) and steady fixed',
                  len(tracks),f,a,b,f'{100*(f-a)/len(tracks):.5f}',
                  sum(int(r['fixed'])*int(r['regular']) for r in tracks))


if __name__=='__main__':
    main()
