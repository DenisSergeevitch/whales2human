"""Post hoc #2282 roster extension using the documented Dominica 134ad alias."""
import argparse
import csv
import runpy
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
SENSOR_TAG = 'sw16_134a'
CLICK_TAG = 'sw16_134ad'
SENSOR_FILE = 'sw16_134aprh13.mat'
SENSOR_SHA = 'c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6'
DEPLOYMENT_SHA = 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'


def click_depths(clall):
    samples = {tag: [] for tag in (CLICK_TAG, SENSOR_TAG)}
    with clall.open(encoding='utf-8-sig') as stream:
        # The hash pins a three-field header and a leading data-row ordinal.
        if stream.readline().split() != ['"sss"', '"tag"', '"z"']:
            raise ValueError('unexpected S429C header')
        for line in stream:
            row = line.split()
            if len(row) == 4 and row[2].strip('"') in samples:
                samples[row[2].strip('"')].append((float(row[1]), float(row[3])))
    if not all(samples.values()):
        raise ValueError('missing S429C alias or namesake control')
    return {tag: np.asarray(values) for tag, values in samples.items()}


def depth_fit(samples, pressure, fs, on, off):
    times, listed = samples.T
    # Keep the same comparison rows throughout the fixed ±5 s lag search.
    keep = np.isfinite(listed) & (times >= on + 5) & (times < off - 5)
    times, listed = times[keep], listed[keep]
    if len(times) < 500:
        raise ValueError('too few in-wear click depths to assess the alias')
    indices = np.arange(len(pressure))

    def at_lag(lag):
        aligned = np.interp((times + lag) * fs, indices, pressure)
        bias = np.median(listed - aligned)
        error = np.median(np.abs(listed - aligned - bias))
        correlation = np.corrcoef(listed, aligned)[0, 1]
        return float(error), float(bias), float(correlation)

    zero = at_lag(0)
    fits = [(lag, *at_lag(lag)) for lag in np.arange(-5, 5.01, .25)]
    best = min(fits, key=lambda fit: (fit[1], abs(fit[0]), fit[0]))
    return len(times), zero, best


def added_tag(base, clall, folder):
    path = folder / SENSOR_FILE
    deployment = HERE.parent / 'behaviour-labels' / 'deployments.csv'
    if base.sha(clall) != base.CLALL_SHA or base.sha(path) != SENSOR_SHA or base.sha(deployment) != DEPLOYMENT_SHA:
        raise ValueError('S429C, 134a sensor or deployment inventory hash mismatch')
    with deployment.open(encoding='utf-8', newline='') as stream:
        row, = (row for row in csv.DictReader(stream) if row['tag'] == SENSOR_TAG)
    on, off = float(row['on_whale_s']), float(row['off_whale_s'])
    samples = click_depths(clall)
    sensor = loadmat(path, variable_names=['p', 'Aw', 'Mw', 'fs'])
    pressure, fs = sensor['p'].ravel(), float(sensor['fs'].item())
    if fs != 12.5 or not np.isfinite(pressure).all() or not 0 <= on < off < (len(pressure) - 1) / fs:
        raise ValueError('unexpected 134a pressure coverage or sampling rate')
    for tag, values in samples.items():
        n, zero, best = depth_fit(values, pressure, fs, on, off)
        print(f'Depth check {tag} to {SENSOR_FILE}: {n}/{len(values)} marks in fixed fit support; '
              f'zero-lag r={zero[2]:+.6f}, listed-minus-pressure offset={zero[1]:+.3f} m, '
              f'centered median absolute error={zero[0]:.3f} m; best tested lag {best[0]:+.2f} s, error={best[1]:.3f} m')
        if tag == CLICK_TAG and not (zero[2] > .95 and zero[0] < 5 and abs(best[0]) <= 1):
            raise ValueError('Dominica alias does not fit the sensor depths')
        if tag == SENSOR_TAG and not (abs(zero[2]) < .8 and best[1] > 5):
            raise ValueError('the namesake control does not clearly disagree')
    times = np.sort(samples[CLICK_TAG][:, 0])
    depth, one_hz, _, _ = base.frame(path)
    _, starts = base.original_windows(depth, one_hz, times)
    if len(starts) < 40 or any(s - 20 < on or s + 40 > off for s, _, _ in starts):
        raise ValueError('134ad window count or wear-envelope check failed')
    if not all(np.isfinite(sensor[key][int(on * fs):int(off * fs)]).all() for key in ('Aw', 'Mw')):
        raise ValueError('nonfinite 134a orientation during verified attachment')
    row = base.load_one(SENSOR_TAG, path, times)
    if row['paired'] != len(starts):
        raise ValueError('134ad paired window loss')
    print(f'Adding {CLICK_TAG} -> {SENSOR_FILE} at the recorded clock, without a fitted shift: '
          f'{row["paired"]} paired windows, {len(np.unique(row["w"][:, 0]))} dives, '
          f'{sum(row["interval_n"])} adjacent intervals, slope {row["original_slope"]:+.6f}; '
          f'latest eligibility envelope ends {min(off - (s + 40) for s, _, _ in starts):g} s before recorded release')
    return dict(row, med=row['A'], slope=row['original_slope'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clall', type=Path)
    parser.add_argument('S06', type=Path)
    parser.add_argument('S06_EXTRA', type=Path)
    args = parser.parse_args()
    diag = SimpleNamespace(**runpy.run_path(str(HERE / 'posthoc_diagnostics.py')))
    extra = added_tag(diag.base, args.clall, args.S06)
    data, short = diag.rows(args.clall, args.S06, args.S06_EXTRA)
    if any(row['tag'] == SENSOR_TAG for row in data):
        raise ValueError('existing diagnostic already includes the sensor tag')
    print(f'Expanded diagnostic before alias: {len(data)} tags, {sum(len(row["w"]) for row in data)} windows; below gate {short}')
    data.append(extra)
    delta, lo, hi, correlation, *_ = diag.stat(data, 'med', 'P')
    slopes = np.asarray([row['slope'] for row in data])
    print(f'Post hoc alias panel: {len(data)} tags, {len({row["tag"][:-1] for row in data})} deployment groups, '
          f'{sum(len(row["w"]) for row in data)} windows; '
          f'D={delta:+.6f} [{lo:+.6f},{hi:+.6f}], r={correlation:+.6f}; '
          f'original mean slope {slopes.mean():+.6f} ({sum(slopes < 0)}/{len(data)} negative)')


if __name__ == '__main__':
    main()
