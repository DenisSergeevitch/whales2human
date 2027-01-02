"""Check the timestamp labels of recorded emissions; never read playback waveforms."""
from datetime import datetime,timedelta
from argparse import ArgumentParser
from pathlib import Path
import csv
import sys

import h5py

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from read_sections import manifest,Remote


def catalogue(cache,local=None):
    for r in manifest():
        file=r['file']
        source=local/file if local else Remote(file,cache)
        start=datetime.fromisoformat(r['begin_utc'][:-1])
        stop=datetime.fromisoformat(r['end_utc'][:-1])
        with h5py.File(source,'r') as f:
            labels=sorted(f.get('emissions',{}))
            inside=[]
            for key in labels:
                when=datetime.strptime(key,'%Y-%m-%d--%H-%M-%S')
                if when+timedelta(seconds=21)>start and when<stop:
                    inside.append(int((when-start).total_seconds()))
            for b in 'ABCD':
                tr=f['recorders/Rec-'+b+'/track/time']
                i=int(r['offset'])
                for k,t in enumerate(tr[i:i+240]):
                    if isinstance(t,bytes):
                        t=t.decode()
                    if datetime.fromisoformat(t)!=start+timedelta(seconds=k):
                        raise ValueError(('Track time mismatch',file,b,k))
            yield (file[:10],len(labels),' '.join(map(str,inside)))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--cache',type=Path)
    p.add_argument('--local',type=Path)
    args=p.parse_args()
    if not args.cache and not args.local:
        p.error('Specify --cache or --local')
    records=list(catalogue(args.cache,args.local))
    with args.output.open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['file_date','in_file','seconds_in_section'])
        out.writerows(records)
