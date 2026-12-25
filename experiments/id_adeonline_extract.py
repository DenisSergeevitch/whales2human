"""Build T-1570 history comparisons from the full reference streams."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
for name, digest in [
    ("adeon_listener.py", "e43937eb6a565e5d13cdb54829a8c938fecc6e3d6b7d77e04c67a82a4a18ab27"),
    ("adeon_attribution.py", "610144d643f23ae13338e35bf0e75cda1433b02676ac07212250ddf352ad157d"),
]:
    assert sha256((here/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(here))
import adeon_attribution as base
import adeon_listener as al



def candidates(times, labels):
    """Build the history before adding the current label."""
    history = {}
    for j, t in enumerate(times):
        previous = sorted(history, key=lambda a: history[a][-1], reverse=True)[:2]
        if len(previous) == 2 and all(len(history[a]) >= 2 for a in previous):
            indices = [i for a in previous for i in history[a][:-3:-1]]
            if all(.05 <= t-times[i] <= 2.50 for i in indices):
                yield j, previous, indices
        history.setdefault(labels[j], []).append(j)


def build(sp, audio, band, envelope, events, arm):
    # Same reference construction as #1435 up to all_sw, before pair exclusions.
    phys = al.invert_3d_phys_clicks(events, sp.c_mps, arm)
    clusters = al.cluster_whales_no_chaining(phys, al.track_whales_3d(phys))
    floor = al.quiet_floor_psd(audio[:, 0])
    tracks = [w for w in clusters if al.classify_track_species(
        audio[:, 0], floor, w["ts"])["cls"] == "SW"]
    events = sorted((float(t), i) for i, w in enumerate(tracks) for t in w["ts"])
    times = np.array([t for t, _ in events])
    labels = np.array([i for _, i in events], dtype=int)
    queries, answer, rows = [], [], []
    if events:
        tracker, errors = base.run_causal_mono_tracker(times, None, "ICI")
        features = [base.extract_click_mono_features(t, audio[:, 0], band[:, 0], envelope[:, 0])
                    for t in times]
        for j, previous, indices in candidates(times, labels):
            block = []
            for i in indices:
                timing = base.compute_ici_pair_features(
                    times[i], times[j], times, tracker[i], tracker[j], errors[j])
                level, spectrum, _ = base.compute_non_ici_pair_features(features[i], features[j])
                block.append(np.r_[timing, level, spectrum])
            rows.append(block)
            answer.append(previous.index(labels[j]) if labels[j] in previous else 2)
            queries.append([*indices, j])
    return dict(times=times, labels=labels, q=np.array(queries, int).reshape(-1, 5),
                x=np.array(rows).reshape(-1, 2, 2, 20), y=np.array(answer, int),
                tracks=len(tracks), site=sp.site, recorder=sp.amar)


def extract(root, out, specs, hashes, by_file=False):
    events = {}
    for sp in specs:
        audio = al.load_flac_4ch(root/sp.filename, expected_sha=hashes[sp.filename])
        band, envelope = al.preprocess_bandpass_env(audio)
        clicks, _ = al.detect_coherent_clicks(band, envelope)
        events[sp.filename] = clicks
        print(sp.filename, len(clicks), flush=True)
        del audio, band, envelope
    calibration = al.calibrate_deployment_geometry(
        [c for seq in events.values() for c in seq], specs[0].c_mps, strict=False)
    assert calibration["passed"]
    for sp in specs:
        audio = al.load_flac_4ch(root/sp.filename, expected_sha=hashes[sp.filename])
        band, envelope = al.preprocess_bandpass_env(audio)
        data = build(sp, audio, band, envelope, events[sp.filename], calibration["L_eff_m"])
        print(sp.date_utc, sp.site, data["tracks"], len(data["times"]),
              np.bincount(data["y"], minlength=3), flush=True)
        key = Path(sp.filename).stem if by_file else sp.date_utc
        np.savez(out/(key+".npz"), **data)
        del audio, band, envelope, data


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:3])
    out.mkdir(exist_ok=True, parents=True)
    hashes = al.load_sha256_map(here/"adeon-listener.sha256")
    units = defaultdict(list)
    for sp in al.HOLDOUT_MANIFEST:
        units[sp.amar].append(sp)
    for name, specs in units.items():
        if len(sys.argv) == 3 or name in sys.argv[3:]:
            extract(root, out, specs, hashes)
