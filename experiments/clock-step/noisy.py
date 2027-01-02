"""Opt-in transient check for noisy audio. See noise-review.md."""
from noise_track import moving


def supplement(a,b,result):
    """Add a single-channel diagnostic, without overriding any jump candidate."""
    ca,cb = moving(a),moving(b)
    out = dict(result,transient_a=ca,transient_b=cb)
    if result['status'] in {'constant','drift','insufficient'} and 'switch' in (ca['state'],cb['state']):
        out.update(status='echo_unresolved',reason='transient_switch_only',
                   baseline_status=result['status'],baseline_reason=result['reason'],
                   lag_ms=None,b_drift_ms=None,step_ms=None,time_a_ms=None)
    return out


def read_audio(path):
    """Validate the sample format before loading a clip."""
    import soundfile as sf
    info = sf.info(path)
    if (info.samplerate, info.channels, info.subtype) != (60000, 1, "PCM_16"):
        raise ValueError("Expected 60 kHz mono PCM16")
    if info.frames > 60000*900:
        raise ValueError("Use clips up to 900 seconds")
    data, _ = sf.read(path, dtype="float32")
    return data


def check_pair(a,b):
    """Apply the frozen #5577 timestamp baseline before the optional screen."""
    from detector import extract,detect
    ta,na=extract(a)
    tb,nb=extract(b)
    return supplement(a,b,detect(ta,tb,na,nb))


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a')
    parser.add_argument('b',nargs='?')
    args=parser.parse_args()
    a=read_audio(args.a)
    report=moving(a) if args.b is None else check_pair(a,read_audio(args.b))
    print(json.dumps(report,indent=2))
