"""Read the fixed T-4710 programs only after checking their versions."""
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import csv
import hashlib
import sys

HERE = Path(__file__).resolve().parent
PINS = {
    'detect':'82357b3d485e561aa560f149d59b5d6efb246fdf036e435c8eb0838dfdee643e',
    'predict':'464979eba79a5bfdbec46745300369b79628fb6c96cc146003235f6334900763',
    'ranges':'00445d5e34a8e3684ed37b18930f8581541852e0a421fc5195803a80eea34f24',
    'read_sections':'73302d28d8c15a6da0f41c9ae09852d2829b56e9191f045086efbaf3411123df',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(folder,names):
    modules = []
    for name in names:
        path = (folder/(name+'.py')).resolve()
        if digest(path)!=PINS[name]:
            raise ValueError('Check T-4710 program '+name)
        spec = spec_from_file_location(name,path)
        m = module_from_spec(spec)
        sys.modules[name] = m
        spec.loader.exec_module(m)
        modules.append(m)
    return modules


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def roster():
    rows = read(HERE/'sections.csv')
    if len(rows)!=9 or len({r['file'][:10] for r in rows})!=9:
        raise ValueError('Check sections')
    return [r for r in rows if r['targets']]


def locked():
    paths = (HERE/'warning.lock').read_text().splitlines()
    for item in paths:
        sha,name = item.split()
        if digest(HERE/name)!=sha:
            raise ValueError('Check frozen file '+name)
    if not {'warnings.csv','coverage.csv','sides.csv','plan.md','sections.csv'}<={
            row.split()[1] for row in paths}:
        raise ValueError('Incomplete lock')
