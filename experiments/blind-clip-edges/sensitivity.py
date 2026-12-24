"""Post-review diagnostics. The original picker and decision stay in test.py."""
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import runpy
import subprocess
import sys

import numpy as np
from scipy.io.wavfile import read
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def nearby(targets, peaks):
    return [min((abs(t-u) for u in peaks), default=np.inf) for t in targets]


def joint(picks, marks):
    if len(picks)<2:
        return np.inf
    return max(abs(picks[0]-marks[0]), abs(picks[-1]-marks[-1]))


def variants(rate, audio):
    # Rebuild the power curve. Verify equivalence to test.py at 12 dB / 18 ms.
    x = audio.astype(float).reshape(len(audio), -1)
    sos = butter(3, [1800, 16000], btype='bandpass', fs=rate, output='sos')
    y = sosfiltfilt(sos, x-x.mean(axis=0), axis=0)
    power = uniform_filter1d(np.mean(y*y, axis=1), round(rate*.0005))
    ratio = 10*np.log10(power.max()/np.median(power))

    def select(db, spacing):
        limit = max(power.max()*10**-2.8, np.median(power)*10**(db/10))
        return (find_peaks(power, height=limit, distance=round(rate*spacing))[0]/rate).tolist()

    return ratio, select(12,.018), select(18,.018), select(12,.060)


def slides(duration, picks, marks):
    # Uniform start on [0, available]. Intersect the two 5 ms windows.
    if len(picks)<2:
        return 0
    span = picks[-1]-picks[0]
    available = duration-span
    lo = max(0, marks[0]-.005, marks[-1]-span-.005)
    hi = min(available, marks[0]+.005, marks[-1]-span+.005)
    return max(0,hi-lo)/available


def cuts(root, mapping, s01):
    assert digest(mapping)=='32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55'
    assert digest(s01)=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
    with mapping.open() as f:
        lines = {r['clip']:int(r['line']) for r in csv.DictReader(f)}
    with s01.open(encoding='utf-8-sig') as f:
        rows = {k:r for k,r in enumerate(csv.DictReader(f),2)}
    waves = sorted(root.glob('*.wav'))
    files = waves + sorted(root.glob('*_selections.txt'))
    listing = ''.join(f'{digest(p)}  {p.name}\n' for p in files)
    assert hashlib.sha256(listing.encode()).hexdigest()=='8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04'
    dates, counts, shifted = defaultdict(list), Counter(), Counter()
    expected = 0
    print('clip Hz mapped_date joint_ms reflected_ms peak/median_dB energy_end_minus_Raven_ms')
    for wave in waves:
        key = wave.stem
        rate, audio = read(wave)
        duration = len(audio)/rate
        with (root/(key+'_selections.txt')).open() as f:
            marks = sorted(float(r['End Time (s)'])-.010 for r in csv.DictReader(f, delimiter='\t'))
        ratio, picks, louder, wider = variants(rate,audio)
        assert picks == detect(rate,audio)
        row = rows.get(lines.get(key))
        date = datetime.strptime(row['Date'],'%d/%m/%Y').date().isoformat() if row else 'unpaired'
        delta = joint(picks,marks)
        reflected = joint([duration-x for x in reversed(picks)],marks)
        print(key,rate,date,round(delta*1000,5),round(reflected*1000,3),
              round(ratio,2),round((picks[-1]-marks[-1])*1000,3))
        dates[date].append(delta<=.005)
        counts['reflected10'] += reflected<=.010
        counts['18dB'] += joint(louder,marks)<=.005
        counts['60ms'] += joint(wider,marks)<=.005
        counts['cap_active'] += int(ratio>40)
        expected += slides(duration,picks,marks)
        for shift in (-50,-20,-10,10,20,50):
            shifted[shift] += joint([x+shift/1000 for x in picks],marks)<=.005
        if row:
            counts['mapped'] += 1
            counts['picks_inside_padding'] += int(picks[0]<.495 or picks[-1]>duration-.495)
            counts['Raven_inside_padding'] += int(marks[0]<.495 or marks[-1]>duration-.495)
            counts['mapped_both_picks'] += joint(picks,[.5,duration-.5])<=.005
            counts['mapped_both_Raven'] += joint(marks,[.5,duration-.5])<=.005
            if rate in (44100,96000):
                k = int(row['nClicks'])
                target = np.cumsum([.5]+[float(row['ICI'+str(j)]) for j in range(1,k)])
                a,b = [np.array(nearby(target,q))<=.005 for q in (picks,marks)]
                print('  row',lines[key],'targets / picks / Raven',k,a.sum(),b.sum(),
                      'first+last covered',int(a[0] and a[-1]),int(b[0] and b[-1]))
                if key=='85':
                    print('  picks >5ms before Raven start / row clicks covered',
                          sum(x<marks[0]-.005 for x in picks),
                          sum(t<=.005 for t in nearby(target,[x for x in picks if x<marks[0]-.005])))
    for date, matches in sorted(dates.items()):
        print(date,sum(matches),'of',len(matches))
    print('summary',dict(counts))
    print('shift in ms and count',dict(shifted))
    print('uniform placement expected joint count',round(expected,5))


def uncut(near,far):
    code = runpy.run_path(str(Path(__file__).with_name('continuous.py')))
    for p,rate,sha in [(near,60000,'04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636'),
                       (far,96000,'da17d763268a7f7387e2df9242e61693e4a5dcd219d22d4c8faf43a941707801')]:
        assert digest(p)==sha
        raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(p),'-f','f32le','-'])
        x = np.frombuffer(raw,dtype='<f4').astype(float)[:30*rate]
        energy,slope = detect(rate,x),code['observe'](rate,x)
        offsets = nearby(energy,slope)
        print(rate,'Hz energy / slope / within 5 ms / median absolute ms',
              len(energy),len(slope),sum(t<=.005 for t in offsets),round(np.median(offsets)*1000,4))
        if p==near:
            a,b = [code['intervals'](z,.15) for z in (energy,slope)]
            print('near 150 ms nearest joint discrepancies in ms',
                  [round(float(1000*min(joint(u,v) for v in b)),3) for u in a])


if __name__=='__main__':
    detect = runpy.run_path(str(Path(__file__).with_name('test.py')))['detect']
    wavs, mapping, s01, near, far = map(Path,sys.argv[1:])
    cuts(wavs,mapping,s01)
    uncut(near,far)
