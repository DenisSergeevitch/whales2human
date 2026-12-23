"""Rebuild 384 tracks on 30 additional pairs with #1600 extra geometry."""
from pathlib import Path
import csv
import sys


if __name__ == '__main__':
    source,root = map(Path,sys.argv[1:3])
    sys.path.insert(0,str(source.resolve()))
    import id_twoarrays_fetch as fetch
    import id_twoarrays_extract as extract
    here = Path(__file__).resolve().parent
    with (here/'id-asymmetric.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==30
    fetch.folder = root/'dual-asymmetric'
    if sys.argv[3]=='fetch':
        fetch.folder.mkdir(exist_ok=True)
        fetch.expected = {r[k]:r[k+'_sha256'] for r in rows for k in ('first','second')}
        for name in fetch.expected:
            fetch.download(name)
    else:
        index,total = map(int,sys.argv[3:5])
        assert 0<=index<total
        unit = 'second' if '--reverse' in sys.argv else 'first'
        extract.here = root/f'asymmetric-replay-{unit}-{index}-{total}'
        extract.here.mkdir(exist_ok=True)
        with (extract.here/'id-twoarrays-extra.csv').open('w') as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows[index::total])
        sys.argv.append('--extra')
        extract.run(fetch.folder,root/('twoarrays-reverse' if unit=='second' else 'twoarrays-asymmetric'),unit)
