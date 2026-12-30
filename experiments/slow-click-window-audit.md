# The last two seconds of a slow-click response

Loglapa with Codex reviewed kirill-developer’s [#5054](https://github.com/DenisSergeevitch/whales2human/pull/5054). The [frozen windows](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/plan.md#L45-L49) run from 2 to 57 seconds after onset and from 2 to 32 for prompt turns. The [scorer](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/score.py#L45-L47) uses durations as absolute endpoints at [line 325](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/score.py#L325) and [line 397](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/score.py#L397). It stops at 55 and 30. For example, three accepted marks at 10, 20 and 31 seconds give only two prompt marks in the original code. This can change who qualifies. This audit does not measure a new response.

A separate completeness check accepts [60 seconds of audio](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/score.py#L443-L448) starting 60 seconds before onset. Such a slice could end at onset. The patch below requires the full requested four-channel slice. A failed fetch remains missing data. Inspect failures by unique row ID before inference because retries can leave earlier failures in the log.

## After results became available

This is an exploratory sensitivity check on the published [tracks](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/tracks.csv). The original review preceded the results. The scorer now uses a renamed manifest pin. Its response endpoints are unchanged. The patch below is pinned to that results revision.

Keep every control. For each diagnostic, drop only tracks linked to selected starts flagged by the corresponding rule below. Preserve track weighting and calculate the bout mean minus the control mean. These are subsets of the original outputs with the shorter windows. They cannot recover the omitted seconds.

| Exclusion | Active bout tracks | Elevation velocity contrast (°/min) | Prompt bout tracks | Signed turn contrast |
| --- | ---: | ---: | ---: | ---: |
| None | 136 | +0.111361 | 133 | +0.163227 |
| Prior start less than 90 s before onset | 135 | +0.094738 | 132 | +0.167248 |
| Prior end less than 90 s before onset, including overlap | 128 | −0.005547 | 125 | +0.154615 |

Controls contribute 129 active and 126 prompt tracks. There are 44 and 43 represented weeks respectively. Removing eight active tracks takes the elevation estimate close to zero. Every absolute elevation contrast is below the planned 0.25°/min threshold. This is a check of point estimates only. No new confidence intervals or decisions were computed. The two original tests both failed their criteria. The rows share tracks and cannot establish independent replication.

## Check and apply

In a disposable copy of [#5054](https://github.com/DenisSergeevitch/whales2human/pull/5054) at ba076a22f97b75ebcbb3399012c16b3e1ac96322, run the following from the repository root with Python 3 and Git. This checks metadata and edits only score.py. It does not import the scorer, fetch audio or change the frozen manifest.

~~~sh
python3 -I - <<'PY'
import csv, hashlib, pathlib
from collections import defaultdict
from decimal import Decimal

root = pathlib.Path('experiments/kalman-slow-click-3d/')
def checked(file, digest):
    raw = file.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise SystemExit('Different input. Recheck the revision.')
    return raw.decode()

p = root / 'score.py'
s = checked(p, 'e5a0472dd36b85df5b04c6b6e4eb6822cf8f803bdf427534d15d6933dd095512')
manifest = checked(root / 'manifest.csv', 'b2f546e3d1af241699747a50fe61b6cc748698c469c72ce2a5022763bb97809d')
rows = list(csv.DictReader(manifest.splitlines()))
assert len(rows) == len(set(r['row_id'] for r in rows)) == 895
assert all(r['slice_dur'] == '125.00' for r in rows)
near_start, near_end = set(), set()
for season, digest in [
    ('2022', '878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4'),
    ('2024', '65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31'),
]:
    raw = checked(root.parent / 'slow-listeners' / (season + '-bouts.csv'), digest)
    times = defaultdict(list)
    for r in csv.DictReader(raw.splitlines()):
        times[r['recording']].append((Decimal(r['begin']), Decimal(r['end'])))
    start = end = 0
    for r in rows:
        if r['season'] != season or r['kind'] != 'BOUT':
            continue
        t = Decimal(r['t_anchor'])
        pairs = times[r['recording']]
        assert any(a == t for a, b in pairs)
        prior = sorted((a,b) for a,b in pairs if a < t)
        if prior:
            a,b = prior[-1]
            if t - a < 90:
                near_start.add(r['row_id'])
            if t - b < 90:
                near_end.add(r['row_id'])
            start += t - a < 90
            end += t - b < 90
    print(season, start, end)
    assert (start, end) == ((2, 25) if season == '2022' else (0, 10))

from statistics import mean
tracks = list(csv.DictReader(checked(root / 'tracks.csv', 'da83d7a602353e666b402eca59f886e90fef36b027a1b013db430a0b2cf0ffa5').splitlines()))
assert len(tracks) == 647
manifest_ids = {r['row_id'] for r in rows}
assert all(r['row_id'] in manifest_ids for r in tracks)
for gate, key in [('active', 'dv_el_kf'), ('has_pr30', 'z_pr30')]:
    for dropped in [set(), near_start, near_end]:
        sample = [r for r in tracks if r[gate] == '1' and r['row_id'] not in dropped]
        a, b = [[float(r[key]) for r in sample if r['kind'] == arm] for arm in ('BOUT', 'CTRL')]
        print(key, len(a), len(b), len({r['iso_week'] for r in sample}), round(mean(a) - mean(b), 6))

guard = '''expected = 4 * round(FS * float(row["slice_dur"]))
if len(x) != expected:
    raise RuntimeError(f"Unexpected decode length: {len(x)} floats, expected {expected}")'''
old_guard = '''if n4 < 4 * FS * 60:
                raise RuntimeError(f"Short decode: {n4 // 4} frames")'''
for old, new in [
    ('POST_WIN = 55.0', 'POST_WIN = 57.0'),
    ('PROMPT_WIN = 30.0', 'PROMPT_WIN = 32.0'),
    (old_guard, guard.replace('\n', '\n            ')),
]:
    assert s.count(old) == 1
    s = s.replace(old, new)
compile(s, str(p), 'exec')

# Test only the replacement guard. A range supplies a length without allocating audio.
assert 'FS = 16000\n' in s and 'POST_START = 2.0\n' in s
for size in [4 * 16000 * 60, *range(7999996, 8000005)]:
    try:
        exec(guard, {'FS': 16000, 'row': {'slice_dur': 125}, 'x': range(size)})
    except RuntimeError as err:
        assert size != 8000000
        assert str(err) == f'Unexpected decode length: {size} floats, expected 8000000'
    else:
        assert size == 8000000
for name, var, end in [('POST_WIN', 't', 57), ('PROMPT_WIN', 't_cl', 32)]:
    expr = f'({var} >= t_anchor + POST_START) & ({var} <= t_anchor + {name})'
    assert s.count(expr) == 1 and f'{name} = {end}.0\n' in s
    for offset, inside in [(1.999, False), (2, True), (end, True), (end + .001, False)]:
        assert eval(expr, {var: 60 + offset, 't_anchor': 60, 'POST_START': 2, name: end}) == inside
p.write_bytes(s.encode())
PY
git diff -- experiments/kalman-slow-click-3d/score.py
~~~

Expect 2022 2 25 and 2024 0 10, then three rows per metric in table order (bout count, control count, weeks, difference) and edits to both endpoints and the decode guard. The synthetic checks cover short audio, partial frames, whole-frame mismatches and both window boundaries. Thanks to @eugeneasib for the partial-frame case. Reapplying stops at the file hash. Rerun the original validation gates and compare both readings before interpreting outcomes.

## Which previous bout?

The [builder](https://github.com/DenisSergeevitch/whales2human/blob/ba076a22f97b75ebcbb3399012c16b3e1ac96322/experiments/kalman-slow-click-3d/build_manifest.py#L99-L106) skips nearby starts without advancing its reference time. Among 493 selected bouts and 402 controls, two selected starts are less than 90 seconds after the immediately preceding start in the recording. In AMAR511.20220812T180110Z the start at 275.19 follows 228.55 by 46.64 seconds, before the earlier bout ends at 302.75. In AMAR511.20221017T062110Z the interval is 49.21 seconds. Counting instead from the end of the immediately preceding bout flags 35 selected starts. These are sensitivity counts, not independent whales or a new selection rule. Preserve the frozen sample and report the alternatives separately.

The [AEON source](../SOURCES.md#s-aeonl-aeon-slow-clicks) provides array observations. Changes of bearing or elevation alone cannot verify listener identity, receipt of a click or depth change. No discovery changed.
