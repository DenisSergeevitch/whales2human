# T-95 · Did the donor finish before the forecast?

**The original 2017-07-01 assignments used future information.**
On the recording clock, 68 of 240 scored
rows use a buzz that ended after the prediction. In 65 it had yet
to begin. Every reversal has 182a as recipient. On 2017-07-05 the
corresponding count is **0 of 300**. This changes which observations
can support a prediction. These counts refer to the **pinned versions**.

**All four studies have since corrected their clocks.** The 68 rows
represent 29 distinct recipient–donor links across the original versions.
The [regular-click check](buzz-regular.md) asks what the 86 recorded
zeros in the corrected pause study can establish.

@aumkara · 2026-12-20 · exploratory chronology audit ·
[frozen links and decisions](buzz-clock-order-plan.md) ·
[additional check](buzz-clock-origin-check.md) ·
[replay](buzz_clock_order.py).

Here a *buzz* is a rapid series of feeding clicks. Each forecast uses
information from one tag (A) to predict an outcome on the other (B).
The question is whether the whole A series was available in time.

## One link shared by all four studies

Take B = `sw17_182a_44` and A = `sw17_182b_35` in
[Isojunno & Miller (2018), Data Sheet 1](https://doi.org/10.3389/fevo.2018.00200).
Their elapsed starts are **15,176.3** and **14,130.4** seconds;
their durations are **14.6** and **10.7** seconds. On the attachment
clock (17:00:35 and 17:17:16), A finishes **34.2 s before** B starts.
This passes the 30–600 s rule. Now change only 182a's origin to
16:55:53, as in [#148](https://github.com/Waland2/whales2human/blob/ab7287907f9caadc40b7b5cbaecb8e9687e6e2b1/theories/failed/buzz-strokes.md#why-the-clock-matters).

| Event | Recording clock UTC |
| --- | ---: |
| B starts · #119, #150, #153 decide | 21:08:49.3 |
| B ends · #127 decides | 21:09:03.9 |
| A starts | 21:12:46.4 |
| A ends | 21:12:57.1 |

A finishes **247.8 s after** B starts and **233.2 s after** B ends.
Reselecting under all four rules gives `sw17_182b_34` instead.
There is a useful counterexample: at `sw17_182a_43` the end of
`sw17_182b_34` is 35.7 s after onset but **1.0 s before** B ends.
For #127 this violates the planned lead but does not reverse decision
order. A one-second margin cannot establish reception.

## Original assignments, with clocks changed

Each study chose a completed A series ending 30–600 s before B
started. All 540 reconstructed primary rows meet that interval on
the attachment clock (range 30.1–596.6 s). Hold the assigned series
fixed. On the recording clock, distinguish **outside the onset window**
from **unfinished when the forecast was issued**. The first includes
too-old and too-recent cues. The second requires a strictly later end.

| Pinned selection and outcome | July 1 rows | Outside | Unfinished | Yet to start | July 5 rows | Outside | Unfinished |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [#119 tilt](https://github.com/ildarshidullin-png/whales2human/blob/8887e3012578096a57d7defc939191bed4618267/experiments/buzz_peaks.py) | 81 | 44 | 27 | 26 | 128 | 3 | 0 |
| [#127 next start](https://github.com/ormeilu/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/experiments/search_time.py) | 58 | 28 | 13 | 12 | 84 | 2 | 0 |
| [#150 peak location](https://github.com/SeiOkami/whales2human/blob/d3df90348020728aee4263f8682819a064051567/experiments/peak_position.py) | 41 | 18 | 10 | 10 | 17 | 0 | 0 |
| [#153 pause](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/experiments/buzz_pause.py) | 60 | 30 | 18 | 17 | 71 | 1 | 0 |

These are **two deployment groups**. Across studies there are 95
distinct ordered B/A links on July 1 and 142 on July 5. On July 1,
29 links (29 B series, 17 A series) use an unfinished record in at
least one study. Moving A another −15 or +15 seconds leaves 27 or
30 such links, respectively. All 68 affected rows occur among 133
with recipient 182a; none among 107 with recipient 182b. Of the 53
distinct links outside the lead window, 50 are on the first day.
The three on the second day cross an edge of the lead interval.
No inference from independent-trial counts is justified.

## Reassigning donors changes which targets qualify

Apply the original selection rules again with the recording origins.
Keep experiment and detachment clock times fixed. Counts below are
**same A / different A / dropped B / added B**, keyed by B series.
Changing only the timestamps on the original list would miss these
changes. The original order check stopped before any fits.

| Study | July 1 | July 5 |
| --- | ---: | ---: |
| #119 | 28 / 34 / 19 / 13 | 122 / 5 / 1 / 0 |
| #127 | 23 / 19 / 16 / 8 | 80 / 3 / 1 / 1 |
| #150 | 19 / 14 / 8 / 15 | 17 / 0 / 0 / 0 |
| #153 | 23 / 19 / 18 / 8 | 68 / 3 / 0 / 1 |

### Comparison with the merged corrections · 2026-12-22

* [#119](https://github.com/DenisSergeevitch/whales2human/blob/a46ceb8b3bf0df7586fb41dc956d1a1f84bdb4b2/theories/failed/buzz-peaks.md)
  and [#127](https://github.com/DenisSergeevitch/whales2human/blob/3a686d6a2c3677d92dd669b0f0c3e610ba218a40/theories/failed/search-time.md#recording-origins)
  already report 27 and 13 unfinished cues respectively. The #119
  selection counts agree on both dates. [#234](https://github.com/DenisSergeevitch/whales2human/pull/234)
  separately challenged the peak definition. Here we retain the
  original definition. All 151 entries in the #127 union
  agree with the [#127 ledger](https://github.com/DenisSergeevitch/whales2human/blob/3a686d6a2c3677d92dd669b0f0c3e610ba218a40/experiments/search-time-pairs.csv).
* [#150](https://github.com/DenisSergeevitch/whales2human/blob/42ea3638be51b07ae486acf9bd1918e19a0d3964/theories/current/peak-position.md)
  and [its review](https://github.com/DenisSergeevitch/whales2human/pull/150#pullrequestreview-6451432260)
  give the same change in **scored** targets: 36 kept their cue, 14
  changed, eight left and 15 entered. The 65 scored targets came from
  118 issued forecasts. The peak comparison remains inconclusive.
* [#153](https://github.com/DenisSergeevitch/whales2human/blob/5301188d4f12c07e80631c737cf89af1f082db41/theories/failed/buzz-pause.md)
  and [its review](https://github.com/DenisSergeevitch/whales2human/pull/153#pullrequestreview-6451435687)
  agree with the [independent replay](buzz-clock-scores.md) on the
  50 and 72 targets, errors and rotations. On the 42 July 1 starts
  shared across clocks, the gain over context changes from +.001589
  to −.005243. None of these checks adds an encounter.

## Which time reference fits the records?

Credit @Waland2 in #148 for identifying the issue. @vezmenov checked
the origin in [#101](https://github.com/vezmenov/whales2human/blob/433e8b39bf2fc4bec77afd03d6480b9bdd97ba6f/theories/failed/pursuit-rate.md#correction-after-the-clock-audit-in-148).
@TeaOwl revised [#121](https://github.com/DenisSergeevitch/whales2human/pull/121)
and [#123](https://github.com/DenisSergeevitch/whales2human/pull/123).
The table of original assignments concerns four other revisions,
each pinned in the first column.

After counting reversals we checked the time reference directly.
In [Isojunno (2020)](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b)
the [field guide](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt)
defines `sfromtot` as seconds from recording start. Subtract it
from `Start_UTC` in each of 3,785 tag minutes. Within each tag every
row gives the same origin. On each clock put the 2018 starts into
half-open minutes, retaining only starts with measured `nBUZZ` on
**both** clocks. In each bin credit at most that many starts.

| Tag | Origin UTC | Shift from attachment | Common / available starts | Attachment matches | Recording matches |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a | 16:55:53 | −282 s | 141 / 142 | 21 | 141 |
| 182b | 17:17:16 | 0 s | 87 / 88 | 87 | 87 |
| 186a | 17:03:51 | 0 s | 182 / 188 | 182 | 182 |
| 186b | 23:08:58 | +5 s | 278 / 278 | 264 | 278 |

The agreement favors the recording origin. The archives share field
observations and may share annotation decisions. This is a consistency
check at minute resolution. It does not validate absolute clock
accuracy, drift, direct sound paths, hearing, intent or independence.
The source teams assigned the series to separate tag wearers. No
waveforms or individual echoes were reclassified. A missing annotation
cannot establish silence. No launch recordings were used.

## Reproduce

Use the original [Data Sheet 1](https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1).
The primary check uses Python 3.11+ standard library only. The optional
second command adds the [minute archive](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd)
and requires `rdata==1.1.0` (tested with Python 3.14, NumPy 2.5.5,
pandas 3.1.2). Its POSIXct/POSIXt warnings are expected: the numeric
times are UTC epoch seconds. Both files are checked by SHA-256.

```sh
python3 -I experiments/buzz_clock_order.py "$D/S101B/Data_Sheet_1.ZIP"
python3 -I experiments/buzz_clock_order.py "$D/S101B/Data_Sheet_1.ZIP" \
  --minutes "$D/S148M/Manuscript_mtab_etab.Rd" --details
```

`original` gives study, B and A series IDs followed by four signed
millisecond leads: attachment onset minus A end, recording onset minus
A end, recording decision minus A end and recording decision minus
A start. `reselected` prints assignments on the second clock. Keep
details local. The agent read pinned methods as text and rebuilt each
selection. A separate decimal-time implementation checked all 540
original and 523 reselected links, individual leads, origins and
common-set counts. Neither calculation checked the original model fits.

Credit the 3S crews, [Lam et al., 2017 cruise report, Tables 3.7–8](https://github.com/vezmenov/whales2human/blob/433e8b39bf2fc4bec77afd03d6480b9bdd97ba6f/SOURCES.md#s101t-paired-tag-times)
for the attachment and exposure schedule as transcribed in the four
studies, Saana Isojunno and Patrick J. O. Miller for the 2018 acoustic
audits and movement summaries, and Isojunno and the [2020 team](https://doi.org/10.1242/jeb.219741)
for the minute series. The 2020 archive is CC BY 4.0. No separate
license assumed for the 2018 supplement. No external code or data
redistributed. To evaluate the forecast claims, rebuild each sample
on verified clocks and repeat the original comparisons and controls.
