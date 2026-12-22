"""Run on Modal with an explicitly selected profile and a fresh --out path."""
import os
import modal

app = modal.App('gudbk-rapid-train-audit')
img = modal.Image.debian_slim(python_version='3.11').apt_install('ffmpeg').pip_install('numpy==2.2.6','scipy==1.15.3','requests==2.32.5')

@app.function(image=img, cpu=2, memory=4096, timeout=900)
def screen():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix='gudbk-') as directory:
        return _screen(os.path.join(directory, 'case1.mp4'))


def _screen(path):
    import hashlib, json, subprocess
    import numpy as np
    import requests
    from scipy.signal import butter, sosfilt
    sha = hashlib.sha256()
    source = 'https://osf.io/download/fvwcd/?version=1'
    with requests.get(source, stream=True, timeout=120) as r:
        print('OSF status',r.status_code, r.headers.get('Content-Length'))
        r.raise_for_status()
        with open(path,'wb') as f:
            for block in r.iter_content(2**20):
                sha.update(block)
                f.write(block)
    assert sha.hexdigest() == '40f144b4f7da39f598ef6a159decb25a2cfa43acbcbb81321390e98c5146f9f8'
    meta = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
      'stream=index,codec_name,codec_type,start_time,duration,sample_rate,channels,r_frame_rate','-of','json',path]))
    print(meta)
    stream = next(s for s in meta['streams'] if s['codec_type']=='audio')
    fs = int(stream['sample_rate'])
    t0 = float(stream['start_time'])
    result = dict(sha256=sha.hexdigest(),meta=meta,screens=[])
    # One channel per check. Each 1 ms bin uses the maximum absolute amplitude
    # of a causal bandpass. A decision is made at bin end, never backdated.
    for ch in range(stream['channels']):
        raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-map','0:a:0',
               '-af',f'pan=mono|c0=c{ch}','-f','f32le','-'])
        x = np.frombuffer(raw,dtype='<f4')
        y = sosfilt(butter(3,[2000,min(15000,fs*.44)],fs=fs,btype='band',output='sos'),x)
        ends = (np.arange(int(len(y)*1000/fs)+1,dtype=np.int64)*fs)//1000
        amp = np.maximum.reduceat(np.abs(y),ends[:-1])
        del raw,x,y
        # Use previous 1 s of bins, updated every 100 ms. Exclude first second.
        ix = np.arange(1000,len(amp),100)
        base = np.array([np.median(amp[i-1000:i]) for i in ix])
        print('channel',ch,'median of prior medians',np.median(base))
        for factor in (8,5,12):
            hits = np.flatnonzero(amp[1000:] > factor*np.maximum(1e-7,np.repeat(base,100)[:len(amp)-1000]))+1001
            peaks = []
            for k in hits:
                if not peaks or k-peaks[-1]>=4:
                    peaks.append(int(k))
            # classify each rolling group of six observed peaks, with no lookahead
            trains = []
            for i in range(5,len(peaks)):
                six = peaks[i-5:i+1]
                if six[-1]-six[0]>=50 and all(5<=b-a<=35 for a,b in zip(six,six[1:])):
                    trains.append(six[-1])
            sec = np.array(trains)/1000+t0
            def scores(anchor):
                return [int(((sec>=anchor-j-5)&(sec<anchor-j)).sum()) for j in (0,5,10)]
            times = [556,556.5,557,558,558.5,559,560]
            scores_by_t = {t:scores(t) for t in times}
            print(ch,factor,len(peaks),len(trains),scores_by_t)
            result['screens'].append(dict(channel=ch,factor=factor,n_peaks=len(peaks),n_completions=len(trains),
                 scores=scores_by_t,passing_bins_ms=trains, peak_ms_near=[k for k in peaks if 535<=k/1000+t0<570],
                 clip_5s_bins_with_train=sum(scores(t)[0]>0 for t in range(10,int(len(amp)/1000+t0)+1,5)),
                 clip_5s_bins=len(range(10,int(len(amp)/1000+t0)+1,5))))
    return result

@app.local_entrypoint()
def main(out: str):
    import json
    if not os.environ.get('MODAL_PROFILE', '').strip():
        raise RuntimeError('Set MODAL_PROFILE to an authorized profile before running.')
    result=screen.remote()
    with open(out,'x') as f:
        json.dump(result,f,indent=2)
