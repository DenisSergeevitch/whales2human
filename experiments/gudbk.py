"""Replay GUDBK annotation timing and optionally check an independent waveform tally."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

FILES = {
    'Case1/Aco_audit_case1.csv': ('y3htf', 1, 'a789cfa62a7ca101963c3c02cf921f7b9e97d1951d75edc6a9f46e43bebcb604'),
    'Case1/Vis_audit_case1.csv': ('56b7j', 1, 'fdbebdd5783435a92a66c69b2ad4a3f0e144d52d6d441ff7c020679cc95a8ef6'),
    'Case2/Vis_audit_case2.xlsx': ('ezund', 2, '8bc5aeed55b96a9df8c4cb46800a4d3e896a6e3a1dcaa46281a29b39920591b3'),
    'Case3/Vis_audit_case3.xlsx': ('98b46', 2, '7258265c32fbe14df70592e6ac39894d51797c942da47c8be6e029e9d261fc1f'),
    'component-aj48p/Aco_audit_case1.xlsx': ('89vcp', 1, '733e4ffc0615ab766f3a7f07c64c470a5a2763a957ef24eac0ce5ca27c8942da'),
}
def sec(s):
    m, n = map(int, s.split(':'))
    return 60*m+n

def read_sheet(path):
    with ZipFile(path) as z:
        strings = [''.join(el.itertext()) for el in fromstring(z.read('xl/sharedStrings.xml'))]
        for row in fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//{*}row'):
            record = {}
            for cell in row.findall('{*}c'):
                val = cell.findtext('{*}v')
                if val is not None:
                    record[cell.get('r')[0]] = strings[int(val)] if cell.get('t')=='s' else val
            if 'C' in record and row.get('r') != '1':
                yield record

def triplet(points, t):
    return [sum(t-i-5 <= p < t-i for p in points) for i in (0,5,10)]

def replay(data):
    paths = [data/p for p in FILES]
    for path, (_, _, digest) in zip(paths, FILES.values()):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'unexpected input {path.name}')
    audio, vis = [list(csv.reader(p.read_text(encoding='utf-8-sig').splitlines()))[1:] for p in paths[:2]]
    assert all(sec(r[0])==float(r[3]) for r in vis)
    contacts = [sec(r[0]) for r in vis if r[2].lower().startswith('contact') or 'hits whale' in r[2]]
    approach = [sec(r[0]) for r in vis if 'towards whale' in r[2]][:2]
    fast = [(sec(a),sec(b)) for a,b,c,d in audio if 'fast clicktrain' in d]
    prior = [(round(float(r['A'])*86400),round(float(r['B'])*86400))
             for r in read_sheet(paths[4]) if 'fast clicktrain' in r.get('D','')]
    assert fast == prior == [(552,568)]
    assert contacts == [557,568,619,623,632,640] and approach == [547,548]
    print('acoustic rows',len(audio),'visual rows',len(vis),'contacts',contacts,'approaches',approach)
    print('fast annotation',fast,'lead after approaches', [fast[0][0]-s for s in approach])
    classes = {'fast RC nf':[552], 'all RC':[sec(r[0]) for r in audio if r[2].startswith('RC')],
               'BUZZ':[sec(r[0]) for r in audio if r[2]=='BUZZ'],
               'CODA(S)':[sec(r[0]) for r in audio if r[2].startswith('CODA')],
               'Rasp':[sec(r[0]) for r in audio if r[2]=='Rasp']}
    for k,points in classes.items():
        print(k, len(points), 'onsets, target/near/far by anchor',
              {t:triplet(points,t) for t in (556,556.5,557,558,558.5,559,560)})
        print('contacts with any preceding onset by window, nested',
              [sum(triplet(points,t)[i]>0 for t in contacts) for i in range(3)])
    for t in (557,559):
        print(t, 'fast annotation overlap seconds', [max(0,min(t-i,568)-max(t-i-5,552)) for i in (0,5,10)])
    for path in paths[2:4]:
        sheet=list(read_sheet(path))
        print(path.name, len(sheet),'visual records')
        for r in sheet:
            if any(s in r['C'].lower() for s in ('swim away rapidly','turns back','increases speed','impacts','begin surface swimming','head-head contact')):
                print(r['F'],round(float(r['D'])),r['C'][:45])

def check_wave(path):
    d=json.loads(path.read_text())
    assert d['sha256']=='40f144b4f7da39f598ef6a159decb25a2cfa43acbcbb81321390e98c5146f9f8'
    t0=float(next(s['start_time'] for s in d['meta']['streams'] if s['codec_type']=='audio'))
    for run in d['screens']:
        # Recompute independently from retained impulses, resetting on each invalid gap.
        streak, ends = [], []
        for p in run['peak_ms_near']:
            if streak and not 5<=p-streak[-1]<=35:
                streak=[]
            streak.append(p)
            if len(streak)>=6 and p-streak[-6]>=50:
                ends.append(p/1000+t0)
        for t, counts in run['scores'].items():
            assert triplet(ends,float(t))==counts
        print('channel, factor',run['channel'],run['factor'],run['scores'],
              'clip positive bins',run['clip_5s_bins_with_train'],'/',run['clip_5s_bins'])
        print('completions near first contact', [p for p in ends if 542<=p<559][:20])
        all_times=[p/1000+t0 for p in run['passing_bins_ms']]
        print('seconds with completions around first impact', sorted(Counter(int(p) for p in all_times if 540<=p<570).items()))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('data',type=Path)
    ap.add_argument('--wave',type=Path)
    args=ap.parse_args()
    replay(args.data)
    if args.wave:
        check_wave(args.wave)
