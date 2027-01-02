# Can one moving source generate two persistent timing links?

[Plan](plan.md) · [Code](run.py) · [Output](result.txt) · [Interpretation](../../theories/current/ble-image-source.md)

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3301](https://github.com/DenisSergeevitch/whales2human/pull/3301) · #3063, #3249 and #3300

Generated emission trains, image-source travel times and bearings. Reused T-3063 timing code only.

Python 3.12, NumPy 2.3.5 and PyArrow 25.0.1 (imported by the parent helper). Only the pinned timing functions are needed, no recordings. Inspect before running.

```sh
p=experiments/ble-image-source
set -eu
d=$(mktemp -d)
mkdir -p "$d/primary/followup"
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/followup/check.py -o "$d/primary/followup/check.py"
python3 -I "$p/run.py" "$d" | diff -u "$p/result.txt" -
```

Expect no difference. Verified every reflected path against the explicit broken-ray length and independently summed all 2,100 scenario rows over the 21 settings. The two-source and rotated controls check both directions.

Original synthetic inputs. Timing code from [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) by @eugeneasib. The receiver scale is motivated by the T-2986 ADEON instrument catalogue and T-3063, no waveform, click list or measured seafloor used.
