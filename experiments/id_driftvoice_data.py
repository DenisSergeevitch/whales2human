"""Reproduce the two edge files per calendar date from #443."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shared_audio


def chosen(middle=False):
    days = defaultdict(list)
    for row in Path(__file__).with_name('shared-repeat.sha256').read_text().splitlines():
        fields = row.split()
        days[fields[2][-20:-12]].append(fields)
    assert len(days) == 23
    for _,rows in sorted(days.items()):
        group = sorted(rows,key=lambda r:r[2])
        if middle:
            if len(group)>=3:
                yield group[len(group)//2]
            continue
        yield group[0]
        if len(group)>1:
            yield group[-1]


def download(row):
    survey,station,name,g,size,digest = row
    path = folder/name
    if not path.exists():
        url = ('https://storage.googleapis.com/noaa-passive-bioacoustic/swfsc/audio/'
               f'{survey}/swfsc-{survey}_{station}/audio/{name}?generation={g}')
        data = subprocess.check_output(['curl','-fsS','--max-time','180','--retry','3',url])
        assert len(data)==int(size) and sha256(data).hexdigest()==digest
        path.write_bytes(data)
    assert path.stat().st_size==int(size) and sha256(path.read_bytes()).hexdigest()==digest
    return path


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)
    index,total = map(int,sys.argv[2:4])
    assert 0<=index<total
    with ThreadPoolExecutor(2) as pool:
        for path in pool.map(download,list(chosen('--middle' in sys.argv))[index::total]):
            out = path.with_suffix('.npz')
            if not out.exists():
                shared_audio.build(path,out)
