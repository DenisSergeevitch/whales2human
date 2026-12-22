# T-496 · Search clicks and the next turn

[Result](../../theories/failed/search-return.md) · [Plan and decisions](plan.md) ·
[Click archive and clocks](../../SOURCES.md#s496r-search-returns) ·
[Movement archive](../../SOURCES.md#s06-depth-and-posture)

## Replay

From the repository root, choose a fresh directory **outside** the
checkout. Tested with CPython 3.12.16. Allow about 1 GB for data.
[fetch.py](fetch.py) uses curl with `--retry-all-errors` to read the authors’ link
as text and download the 11 files. It checks [SHA-256](files.sha256)
and can resume partial downloads. Alternatively, save the supplement’s
`clall.txt` in `$D` and the ten listed
[Mendeley v2](https://data.mendeley.com/datasets/msvscjgtfp/2)
files under `$D/S06`. Keep the original bytes. No manual marking.

```sh
D=../turn-data
X=experiments/search-return
python3 -m venv "$D/env"
py="$D/env/bin/python"
"$py" -m pip install numpy==2.4.6 scipy==1.17.1
"$py" -I "$X/fetch.py" "$D"
"$py" -I "$X/test.py"
"$py" -I "$X/score.py" "$D" --out "$D/dev.csv"
"$py" -I "$X/score.py" "$D" --later --out "$D/april.csv"
"$py" -I "$X/check.py" "$D" "$D/dev.csv" "$D/april.csv"
"$py" -I "$X/summary.py" "$D/dev.csv" "$D/april.csv"
```

On Windows use `$D/env/Scripts/python.exe` for the environment’s
interpreter. Expect **.27468404 → .27463586** on development and
**.27281730 → .27311264** in April. [check.py](check.py) uses decimal
timestamps, a direct gap scan, complex horizontal vectors and augmented
least squares. It verifies all 7,842 rows including source lines and
the three predictions within 1e−8. This checks the calculation on the
same records. [test.py](test.py) exercises timing boundaries, duplicate
tolerance, past-only indexing, turn geometry and date weighting.
Changing A’s movement after cutoff and B’s after issue changes the
synthetic target without changing any predictor.

The two local CSV files list every forecast. `sec` is issue time on
the first tag in the pair code. `lastA/B` are the last source lines by
cutoff and `returnA/B` the latest qualifying confirmation lines (header
= 1, zero if none). `countA` counts confirmations. `separation` is the
absolute depth difference in metres. Turn and prediction columns are
in log(1 + degrees). For each row subtract squared error of `plusA`
from that of `history` using `target_log`. A negative difference is a
loss. `neither` omits both current flags. Keep these tables local.

## Coverage

These are ten-second opportunities in both directions. The two records
at each time share a setting. Exclude suspect copies first, then require
both recent click histories. None of the remaining opportunities lacked
movement history, sufficient depth or full follow-up. We can measure a
turn without another click.

| Pair | Grid | Possible copy | Inadequate recent marks | Scored | Both flagged |
| --- | ---: | ---: | ---: | ---: | ---: |
| 14_119ab | 6,312 | 314 | 4,830 | 1,168 | 36 |
| 15_061bc | 4,592 | 208 | 2,930 | 1,454 | 30 |
| 15_078ac | 6,620 | 300 | 4,546 | 1,774 | 48 |
| 15_090ab | 6,492 | 194 | 4,416 | 1,882 | 68 |
| 15_091ab | 7,130 | 200 | 5,366 | 1,564 | 46 |

Across the eight development tags, 221,688 marks gave 219,514 regular
gaps and 1,828 return confirmations before screening. There were
1,035 flags in 3,139 paired intervals, at most one confirmation per
direction per interval. April had 50,241 marks, 49,667 regular gaps
and 512 confirmations before screening. Its 782 paired intervals gave
287 flags with one double confirmation. These counts concern search
clicks, with no coda boundaries assumed.

## Challenges

[score.py](score.py) fits every learned quantity on training dates.
The 999 circular shifts rotate A flags within direction and ten-minute
block, preserving the order and count of flags among eligible rows
up to a wrap. All 1,035 flags were in mixed blocks. The comparison
breaks their relationship with other A features too. The middle 90%
of these shifted scores ran from −0.0929% to +0.0380%. For sensitivity
to dates, omitting each in table order and refitting gave
−0.00690%, +0.01519%, +0.00207% and +0.03861%.

| Change | Development n | Saving | April n | Saving |
| --- | ---: | ---: | ---: | ---: |
| Planned 5 s allowance | 6,278 | +0.0175% | 1,564 | −0.1083% |
| 10 s allowance | 6,340 | −0.1656% | 1,582 | −0.2590% |
| Wider copy veto | 5,812 | +0.0316% | 1,518 | −0.1625% |
| Remove partial matches | 6,218 | +0.0076% | 1,534 | −0.1005% |
| Separate known wearers | 4,824 | −0.0065% | 1,564 | −0.0448% |

- The [primary veto](plan.md) uses five consecutive marks. Widening
  the veto looks 30 s beyond the cutoff and is diagnostic only.
  The post hoc partial-match check removes both directions if half
  or more of the smaller set of marks in the last 10 s align one to
  one within 3 ms at a common lag of at most 3 s either way.
- [T-210](../recipient-sex-plan.md#before-scoring),
  [S19A](../../SOURCES.md#s19a-retagged-deployment) and
  [S196T](../../SOURCES.md#s196t-tag-inventory) identify Fork on
  078/090 and TBB on 119/091. Check the tag prefix of REC, Name and
  nonzero IDN against Table 1 by date. We could not confirm 061c
  there. The separate-wearer diagnostic omits 061, trains on 078 and
  090 for 119 and 091, and on 119 alone for 078 and 090.
- The primary April clock adds 2011.47 s. Offsets 2000.20 and 2022.74 s
  gave −0.0730% on 1,682 and −0.0480% on 1,668 forecasts, changing
  eligibility as well as pairing. Within each tag the median absolute
  disagreement between click-file depth and pressure at the preceding
  sample was 0.044–0.827 m. This cannot settle between-tag timing.
  At cutoff the two depths differed by more than 20 m in 2,631/3,139
  development intervals and 666/782 in April. Horizontal range, echoes
  and competing emitters remain unresolved.
- In [check.py](check.py) delete a run of one to three consecutive
  marks from an otherwise regular stretch, keeping the two regular
  gaps after the new long gap. Require recent click eligibility on
  that tag. Minimum deletions of one, two and three sufficed in 93,
  919 and 2,706 development controls respectively, and 17, 252 and
  919 in April. This challenges the flag alone, without changing the
  other tag, reconstructing the full sample or estimating a miss rate.
- [summary.py](summary.py) computes the best constant added to the
  history forecast on flagged cases. It is the weighted mean residual
  among flags, truncated at zero for an increase only. Give each row
  weight inversely proportional to its date’s sample size. Allowing
  either sign gives −0.01424 in development and +0.00166 in April,
  saving 0.01205% and 0.00019% with hindsight. This bound applies
  only to a constant correction of the fixed predictions.
