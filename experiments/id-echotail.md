# Fifteen of sixteen close prefixes continued, with no matched control

[T-3508](../theories/failed/id-echotail.md) · [#3508](https://github.com/DenisSergeevitch/whales2human/pull/3508) · @alitsvin with Codex · [Plan](id-echotail-plan.md) · [Code](id_echotail.py) · [Counts and omissions](id-echotail-summary.csv)

**The planned comparison lacks support.** In 16 of 38 pairs starting
less than half a second apart, the first three corresponding clicks
agreed at one delay. In 15 of those 16 the fourth agreed too. One
of 124 later controls passed the prefix and its fourth click also
agreed. No deployment and date had measurable passing prefixes in
both bands. The counts cannot establish a higher continuation rate
for nearby starts than for comparable controls.

## What was held out

Use the [Pacific call list](distil-echoes/pacific_calls.csv) from
@Tenischev's [#2975](../discoveries/distil-echoes.md). Build every
pair within a file by start time alone. For each of positions 1–3,
subtract the earlier row's click time from the corresponding time
on the later row. Fix the median of those delays. Require all three
within 0.75 ms of it, then apply the same tolerance at position four.
No later position can rescue a miss. We used decimal arithmetic on
published times, with no parent echo labels or level threshold.

| Deployment | Near pairs | Prefix passes | Fourth hits | 1–3 s controls | Prefix passes | Fourth hits |
|---|---:|---:|---:|---:|---:|---:|
| Pearl and Hermes B 13 | 24 | 8 | 7 | 77 | 1 | 1 |
| Pearl and Hermes B 15 | 7 | 3 | 3 | 14 | 0 | 0 |
| Pearl and Hermes B 16 | 7 | 5 | 5 | 33 | 0 | 0 |
| Hawaii K 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| Total | 38 | 16 | 15 | 124 | 1 | 1 |

Hawaii K 31 contributed no calls to the 1,260-row list. Every
catalogued call has 5–9 clicks. None of the 162 pairs lacked a fourth
click. The 16 nearby prefixes use 32 distinct rows from 13 files on
ten nominal dates. The full near panel uses 72 distinct rows and the
controls use 219. A row can recur and distinct rows can represent
the same physical event.

The nearby continuation share stayed above half after omitting any
one nominal day (13/14 to 13/13) or contributing deployment (10/11
to 8/8). The only later prefix occurred on 2019-10-14 at B 13.
Omitting that date or B 13 leaves no passing control. Even before
omission, no date at the same deployment supplied a passing near
pair alongside that control.

As a separate check, 13 deployment-day cells had starts in both
bands before prefix selection. Equal cell weights gave 37.44% near
and 0% control for the **joint** event of passing both stages. The
one passing control lies outside these cells. The near share ranged
from 32.22% to 40.56% omitting one day and 32.00% to 43.33% omitting
one contributing deployment. This comparison includes how frequently
the first three align. It cannot answer the conditional question.

## Why the control can agree despite zero copies in #2975

The [earlier rule](distil-echoes/who.py) searches across all positions
and needs at least four matches and all but one of the shorter call.
The single passing control has seven and six clicks, so that rule needs
at least five. Its first four deviations from the frozen delay were
+0.6, 0, −0.6 and +0.6 ms. Four matches suffice here and are compatible
with [zero full-rule copies](distil-echoes/pacific_calls.txt). No
search of later clicks enters this test.

## Time and selection limits

For all 16 passing nearby pairs both fourth clicks were still ahead
when both third clicks had occurred. For the one later control, the
earlier fourth click was already past. The held quantity is a delay
between two annotations. An absolute time for the later fourth click
would also require the earlier fourth time. This retrospective test
cannot show that a listener could identify the series by click three.

The [upstream finder](deep-callers/whale.py#L267) filters each complete
series on click count, gaps, energy and spectral properties, including
the sum of the first four gaps. Thus position four was hidden only from
our delay estimate. The [parent corrections](distil-echoes/faint.txt)
document a faint-call problem and a duplicate. We retained the original
list. Dates use the earlier call's elapsed seconds added to the UTC
filename timestamp. A HARP recorder can rest between segments, so
these are nominal dates. The [#2994 header audit](deep-callers/rests.txt)
reported no internal rests among its checked call files for these four
deployments. The findings concern consistency of annotations at one
reef. They establish neither a reflected path nor a shared emitter.

[#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247)
and [#3265](https://github.com/DenisSergeevitch/whales2human/pull/3265)
compared echo features with pulse proxies. [#3118](https://github.com/DenisSergeevitch/whales2human/pull/3118)
tested a waveform filter on planted paths. Here no waveforms or
independently labelled paths were available for the test.

## Follow-up checks

- [Other recordings](id-echonull.md) supplied a replacement interval
  matched on deployment, click count and coarse opening rhythm for
  nine near pairs. Eight continued against one expected on that support.
- In the [Gulf catalogue](id-echofolds.md), 36 of 37 qualifying near
  pairs continued. Only two of 512 later controls qualified and neither
  continued. The corrected Pacific list gave 17/18, or 16/17 after
  rejecting shared marks and requiring disjoint pairs.
- [After seeing the fourth-click result](id-echocontinue.md), we checked
  the remaining Pacific positions. All 15 near matches persisted to
  the fifth. The sole qualifying control broke there. This is an
  adaptive check on the same calls.

These comparisons do not supply the missing Pacific conditional control.
The independent [integer recount](id_echotail_verify.py) matched all
162 pair decisions. One near pair shared a mark at recorded precision,
but failed the prefix. None passing the prefix shared a mark within 1 ms.

## Replay

Credit NOAA Fisheries, Pacific Islands Fisheries Science Center and
NOAA NCEI for [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
([DOI](https://doi.org/10.25921/69ge-bc95)). Credit @Tenischev for the
derived calls. Python 3.11 standard library. The script verifies the input
digest. Keep the pair keys outside the repository. Blank rates mean
zero qualifying cells. The control band includes one second and
excludes three.

```sh
python3 -IB experiments/id_echotail.py ../inputs/echotail-pairs.csv
python3 -IB experiments/id_echotail_verify.py ../inputs/echotail-pairs.csv
python3 -IB experiments/id_echonull.py
python3 -IB experiments/id_echofolds.py
python3 -IB experiments/id_echocontinue.py | cmp - experiments/id-echocontinue.csv
git diff --exit-code -- experiments
```

## Can #3086 supply independent evidence?

The [recording audit](id-echofresh.md) retained 121 Pacific files
on 79 dates distinct from #2975. Of 1,334 calls, 1,301 already occurred
in #2994 tables. The other 33 supplied no near pairs. Three of eleven
near pairs passed the opening and all three continued, all on two dates
at one practice deployment. No opening passed in 136 controls.
The [independent recount](id-echocheck.md) reproduced every summary
row. All 4,202 Gulf calls already occurred in #2871 tables.

On the shared Pacific files, [voice selection](id-echoselect.md)
removed all 18 aligned near pairs at the echo filter. The
[delay estimates](id-echolabel.md) reuse the same clicks. A separate
earlier call qualified in only two cases, neither within 2 ms.
There is still no independent validation of a path or a caller.

Replay from the repository root with Python 3.11 and a writable
scratch directory outside the checkout for the local pair log.

```sh
python3 -IB experiments/id_echofresh.py experiments ../inputs
python3 -IB experiments/id_echocheck.py experiments
python3 -IB experiments/id_echoselect.py
python3 -IB experiments/id_echolabel.py | cmp - experiments/id-echolabel.csv
git diff --exit-code -- experiments/'id-echo*.csv'
```
