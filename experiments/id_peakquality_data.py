"""Generate channel 2 candidates and local descriptors from source FLACs."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

FS = 16000
EPS = 1e-12


def features(raw, events):
    band, env = listener.preprocess_bandpass_env(raw)
    w = np.arange(-64, 64)
    flanks = np.r_[np.arange(-320, -80), np.arange(80, 320)]
    hz = np.fft.rfftfreq(256, 1/FS)
    edges = np.linspace(500, 7800, 13)
    blocks = [np.median(env[i:i+2*FS]) for i in range(0,len(raw),2*FS)]
    centers = np.rint(events*FS).astype(int)
    for begin in range(0, len(centers), 1024):
        t = centers[begin:begin+1024]
        idx = t[:,None]+w
        peak = env[t].astype(float)
        snr = 20*np.log10((peak+EPS)/(np.array(blocks)[t//(2*FS)].astype(float)+EPS))
        e = band[idx].astype(float)**2
        rms = np.sqrt(e.mean(1))
        crest = 20*np.log10((rms+EPS)/(peak+EPS))
        fractions = [e[:, (w >= -n) & (w < n)].sum(1)/(e.sum(1)+EPS) for n in (8,32)]
        side = band[np.clip(t[:,None]+flanks,0,len(raw)-1)].astype(float)
        contrast = 20*np.log10((rms+EPS)/(np.sqrt((side**2).mean(1))+EPS))
        x = raw[idx].astype(float)
        x -= x.mean(1,keepdims=True)
        power = abs(np.fft.rfft(x*np.hanning(128), n=256, axis=1))**2
        power /= np.maximum(power[:, (hz >= 500) & (hz <= 7800)].sum(1,keepdims=True), EPS)
        shape = np.stack([power[:,(hz >= lo)&(hz < hi)].mean(1)
                          for lo,hi in zip(edges, edges[1:])], axis=1)
        shape = 10*np.log10(shape+EPS)
        shape -= shape.mean(1,keepdims=True)
        yield np.column_stack([snr, crest, *fractions, contrast, shape])


def extract(path, digest, out, labels=None):
    assert sha256(path.read_bytes()).hexdigest() == digest
    raw, fs = sf.read(path, dtype='float32')
    assert fs == FS and raw.shape[1] == 4
    raw = raw[:,1].copy()
    times, _ = peaks.extract(raw, listener)
    x = np.concatenate(list(features(raw, times)))
    assert np.isfinite(x).all()
    data = dict(times=times, x=x)
    if labels is not None:
        with np.load(labels) as f:
            target = f['times']
        extended = np.r_[-np.inf, target, np.inf]
        ix = np.searchsorted(extended, times)
        nearest = np.minimum(times-extended[ix-1],extended[ix]-times)
        data['y'] = nearest <= .001+1e-10
    np.savez(out/(path.stem+'.npz'), **data)
    print(path.stem, len(times), data['y'].sum() if 'y' in data else '-', flush=True)


def run(src, root, group):
    out = root/'quality1622'
    out.mkdir(exist_ok=True, parents=True)
    if group == 'SAV':
        hashes = listener.load_sha256_map(src/'adeon-listener.sha256')
        for s in listener.HOLDOUT_MANIFEST:
            if s.site == 'SAV':
                extract(root/'ADEON'/s.filename, hashes[s.filename], out,
                        root/'adeonline-data'/(s.date_utc+'.npz'))
    else:
        with (src/'id-twoarrays.csv').open() as f:
            for r in csv.DictReader(f):
                extract(root/'dual-audio'/r[group], r[group+'_sha256'], out)


if __name__ == '__main__':
    source, mono, folder = map(Path, sys.argv[1:4])
    sys.path[:0] = [str(source.resolve()), str(mono.resolve())]
    import adeon_listener as listener
    import id_crossmono_peaks as peaks
    run(source, folder, sys.argv[4])
