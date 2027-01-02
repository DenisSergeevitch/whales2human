"""Fetch only the pinned public data files to an external directory."""
import hashlib
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIT = 'https://raw.githubusercontent.com/laiagf/WeakDetector/'
REV = '63e11b491d613bc3564c77f24f67f218d8e0288e'
ROOT = GIT + REV + '/'
EXP = ROOT + 'experiments/experiment_'
RANDOM = '/split=random,train_sources=all,min_snr=0/'
URLS = {
    '4min-391c6061.csv': GIT + '391c60611f417a7570e0e025b3746565e781cc6f/files/4minDataset.csv',
    '4min-ce4b74d3.csv': GIT + 'ce4b74d3bcc22b310a5973c1f698411572169d23/files/4minDataset.csv',
    'hc-dataset.csv': (EXP + 'HandcraftedFeatures/run_outputs/240/features=RMS' + RANDOM
                       + 'LR_5/0/model.batch_size=8,model.kernel_size=20,model.levels=8,model.n_hid=10/dataset.csv'),
    'vae-dataset.csv': (EXP + 'VAE/run_outputs/240/dataset=spectrogram' + RANDOM
                        + '24/random_state=1/dataset.csv'),
    '4min-6f3a1e2f.csv': GIT + '6f3a1e2f5285f8593802790a1022f02a709879ef/files/4minDataset.csv',
    '4min-8ef6e919.csv': GIT + '8ef6e919f982f28742274f3789afdd4495062685/files/4minDataset.csv',
}


def fetch(output):
    if output.is_relative_to(HERE.parents[1]):
        raise SystemExit('Choose a data directory outside this checkout')
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        expected, key = line.split()
        target = output / key
        name = target.name
        group = key.split('/')[0]
        if group == 'experiments':
            continue
        if group == 'pam':
            url = f'https://zenodo.org/api/records/22879232/files/{name}/content'
        elif group == 's28v':
            url = 'https://ndownloader.figshare.com/files/35056751'
        elif name.startswith(('dev-', 'eval-')):
            fold, site = target.stem.split('-', 1)
            url = ('https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2015/'
                   f'products/detections/dclde_2015_{site.lower()}_annotations_hf_{fold}/data/{site}.csv')
        else:
            url = URLS.get(name, ROOT + 'files/' + name)
        if target.exists():
            data = target.read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=90) as response:
                data = response.read(10_000_000)
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(f'Unexpected digest for {key}. No replacement made.')
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(data)
        print('Verified', key)


if __name__ == '__main__':
    fetch(Path(sys.argv[1]).resolve())
