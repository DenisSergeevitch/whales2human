# T-3337 · The heart of a humpback calf

[Page](../../theories/current/calf-heart.md) · [Plan](plan.md) · [#3337](https://github.com/DenisSergeevitch/whales2human/pull/3337)

**Repeat the vote in a minute** from the published envelopes of the still windows, 20 samples a second:

```sh
pip install numpy scipy matplotlib
python from_windows.py     # expected: results/from-windows.txt
python fig.py              # the figure
```

**From the raw tags** (41 GB are read as a stream, about 2 GB of sensor frames are kept):

```sh
mkdir sens
python stream.py mn247a sens     # one archive, and so on for the others. The first calf is mn238 there and mn238a here
python heart.py sens mn247a      # frozen with the plan, expected: results/mn247a.json
python recount.py sens mn247a    # second program, results/recount.txt
```

| File | What it does |
| --- | --- |
| [heart.py](heart.py) | the frozen rule. `--everywhere` drops the depth rule, for the tag that floated |
| [recount.py](recount.py) | the same rule by other means, no shared code |
| [stroke.py](stroke.py) | does the body sway at the period of the beat? [Output](results/stroke.txt), in thousandths of g |
| [along.py](along.py) | does the rate drift smoothly? [Output](results/along.txt) |
| [pooled.py](pooled.py) | all still windows of a tag together, no threshold. [Output](results/pooled.txt) |
| [tones.py](tones.py) | unplanned: vibration above 12 Hz around the jolts. [Output](results/tones.txt) |
| [other.py](other.py) | the vote with each threshold moved. [Output](results/other-thresholds.txt) |
| [stream.py](stream.py), [rz.py](rz.py) | our reader of raw DTAG-3 files. The archives over 4 GB carry wrong addresses, which it mends |
| [inputs.txt](inputs.txt) | names, sizes and MD5 of the archives, as Zenodo gives them. The CRC of every file inside was checked |

`results/mn*.json` list every window: file, second, height of the peak, period, depth in counts. `mn238b002-bare.json` is the tag that had come off, read with `--everywhere`.

The sampling rate differs between tags (200, 250 and 625 a second). It is taken from the clock of the tag.
