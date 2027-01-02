"""Offline screen of two independently marked, calibrated stereo arrivals."""
import argparse
import json
from pathlib import Path
import numpy as np

RATE=60000
HALF=30
FAR=12000
NEAR=1080
MARGIN=HALF+12+8


def refuse(reason,**evidence):
    return dict(caller=None,reason=reason,**evidence)


def correlation(signal, template):
    """Absolute normalized correlation at every full overlap, no padding."""
    h=template-template.mean()
    power=h@h
    if power<=0:
        return np.zeros(len(signal)-len(h)+1)
    def sums(x):
        c=np.cumsum(np.r_[0.,x])
        return c[len(h):]-c[:-len(h)]
    denom=np.maximum(0.,sums(signal*signal)-sums(signal)**2/len(h))
    dot=np.abs(np.correlate(signal,h,'valid'))
    out=np.divide(dot,np.sqrt(power*denom),out=np.zeros_like(dot),where=denom>1e-14)
    return np.minimum(out,1.)


def peak(signal,t,h,width):
    scores=correlation(signal[t-HALF-width:t+HALF+width+1],h)
    k=int(scores.argmax())
    return k-width,float(scores[k])


def earlier(signal,t,h):
    scores=correlation(signal[t-FAR-HALF:t-NEAR+HALF+1],h)
    k=int(scores.argmax())
    return FAR-k,float(scores[k])


def travel(config):
    v=float(config['speed_m_s'])
    xyz=np.asarray(config['receivers_m'],dtype=float)
    mouths=np.asarray(config['mouths_m'],dtype=float)
    if xyz.shape!=(4,3) or mouths.shape!=(2,3) or not np.isfinite(v) or v<=0:
        raise ValueError('geometry')
    if not np.isfinite(xyz).all() or not np.isfinite(mouths).all():
        raise ValueError('geometry')
    apertures=np.linalg.norm(xyz[1::2]-xyz[::2],axis=1)*RATE/v
    if (apertures<=0).any() or (apertures>8).any():
        raise ValueError('unsupported aperture')
    times=np.linalg.norm(xyz[None,:,:]-mouths[:,None,:],axis=2)*RATE/v
    return times[:,[2,1,3]]-times[:,[0,0,2]],apertures


def review(a,b,marks,config):
    """Sample coordinates are local to the supplied arrays. B + offset maps to A."""
    if any(x.ndim!=2 or x.shape[1]!=2 for x in (a,b)):
        return refuse('requires_two_stereo_tags')
    if len(marks)!=2 or any(type(t) is not int for t in marks):
        return refuse('missing_marks')
    try:
        offset=float(config['b_to_a_samples'])
        bound=float(config['clock_bound_samples'])
        predicted,limits=travel(config)
    except (ValueError,TypeError,KeyError,OverflowError):
        return refuse('missing_or_unsupported_calibration')
    if not np.isfinite([offset,bound]).all() or not 0<=bound<=60:
        return refuse('uncertain_clock')
    if config.get('history_complete') is not True:
        return refuse('unverified_history')
    centres=[]
    templates=[]
    within=[]
    previous=[]
    for x,m in zip((a,b),marks,strict=True):
        if m<FAR+MARGIN or m+MARGIN>=len(x):
            return refuse('short_window')
        area=x[m-FAR-MARGIN:m+MARGIN+1]
        if not np.isfinite(area).all():
            return refuse('invalid_audio')
        if np.max(np.abs(x[m-MARGIN:m+MARGIN+1]))>=.999:
            return refuse('clipping')
        t=m-12+int(np.abs(x[m-12:m+13,0]).argmax())
        h=x[t-HALF:t+HALF+1,0].astype(float)
        if np.var(h)<=0:
            return refuse('flat_waveform')
        centres.append(t)
        templates.append(h)
        within.append(peak(x[:,1],t,h,8))
        previous.append(earlier(x[:,0],t,h))
    shift,match=peak(b[:,0],centres[1],templates[0],6)
    delay=centres[1]+offset+shift-centres[0]
    sign='A' if delay>0 else 'B' if delay<0 else None
    d=np.array([delay,within[0][0],within[1][0]])
    evidence=dict(delay_only=sign,measured_samples=d.tolist(),
                  expected_samples=predicted.tolist(),match=match,
                  stereo_scores=[p[1] for p in within],previous=previous)
    if match<.60 or min(p[1] for p in within)<.70:
        return refuse('weak_match',**evidence)
    if (np.abs(d[1:])>np.ceil(limits)).any():
        return refuse('impossible_direction',**evidence)
    compatible=np.all(np.abs(predicted-d)<=np.array([6+bound,1.5,1.5]),axis=1)
    candidates=[k for k,ok in zip('AB',compatible) if ok]
    if len(candidates)!=1:
        return refuse('multiple_sites' if candidates else 'no_site',**evidence)
    site=candidates[0]
    evidence.update(geometry_only=site)
    if max(p[1] for p in previous)>=.75:
        return refuse('possible_copy',**evidence)
    evidence.update(site=site)
    checks=['wearers_verified','direct_paths_verified','other_sources_excluded','calibration_verified']
    if not all(config.get(k) is True for k in checks):
        return refuse('external_checks_missing',**evidence)
    return dict(caller=site,reason='conditional_assignment',**evidence)


def audio(paths,config):
    import soundfile as sf
    with sf.SoundFile(paths[0]) as a,sf.SoundFile(paths[1]) as b:
        if a.samplerate!=RATE or b.samplerate!=RATE:
            return refuse('unsupported_rate')
        if a.channels!=2 or b.channels!=2:
            return refuse('requires_two_stereo_tags')
        marks=config.get('marks',[])
        if not isinstance(marks,list) or len(marks)!=2 or not all(type(t) is int for t in marks):
            return refuse('missing_marks')
        windows=[]
        for x,m in zip((a,b),marks,strict=True):
            if m<FAR+MARGIN or m+MARGIN>=len(x):
                return refuse('short_window')
            x.seek(m-FAR-MARGIN)
            windows.append(x.read(FAR+2*MARGIN+1,dtype='float64',always_2d=True))
        local=dict(config)
        try:
            local['b_to_a_samples']=float(local['b_to_a_samples'])+marks[1]-marks[0]
        except (KeyError,ValueError,TypeError,OverflowError):
            return refuse('missing_or_unsupported_calibration')
        return review(*windows,[FAR+MARGIN]*2,local)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a')
    parser.add_argument('b')
    parser.add_argument('config',type=Path)
    opt=parser.parse_args()
    print(json.dumps(audio((opt.a,opt.b),json.loads(opt.config.read_text())),indent=2,allow_nan=False))
