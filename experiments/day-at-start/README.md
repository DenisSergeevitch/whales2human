# T-3774 · Two separate checks can miss the same use of later sound

[Plan](plan.md) · [Clock note before scoring](clock-note.md) · [Counts](result.txt) · [#3774](https://github.com/DenisSergeevitch/whales2human/pull/3774) · 27 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**Of 6,080 files on days marked for sperm whales and with earlier tracks, 324 would lose the mark at the start of the recording.** In 154 of the 324 cases, two seemingly reassuring checks both pass. Hide the recording itself and the day still qualifies. Restore it and hide the rest of the day and the day still qualifies. Hide both at once and the evidence goes away.

The [minute tables of @lemonleks](../../tools/whale-minutes.md#are-they-all-sperm-whales)
give the *whole day* a label. This makes sense for [checking completed studies](../which-animal/README.md)
as @abarsegov did, and for [the reruns](../whale-minutes/studies.md).
If the label decides whether to **issue** a forecast, apply the cutoff to
the selection too. The audit does not show that any published effect
came from this selection.

## One file to check by hand

At Blake Escarpment on 28 April 2020, look up recorder `BLE2019-705`
at `031956Z`. A mark here means a track whose clicks have a measurable
spacing between pulses. The [day rule](../whale-minutes/days.py) needs
at least 15% of tracks marked at a 16 kHz recorder to label it S.

| Information used | Marked tracks / all tracks | S? |
|---|---:|---|
| D · Whole day | 5 / 12 | Yes |
| X · Whole day except this recording | 4 / 11 | Yes |
| F · Earlier files and this recording | 1 / 5 | Yes |
| P · Earlier files alone | 0 / 4 | No, unresolved |

Both the focal recording and later sound can supply enough marks on
their own. An example in the other direction is `AE22023-705` on
31 July 2023 at `190128Z`. The only mark in six tracks comes from that
recording. Hiding it leaves zero in four, and the label changes to O,
for likely other animals. These examples were picked **after** scoring.

## How often and what changes?

We reconstructed all 1,364 recorder-day labels and their track, pulse
and file counts from 15,832 tracks in 8,742 recordings at 32 deployments.
A track belongs to its recorder and file. Several tracks may belong to
one animal. [The plan](plan.md) gives the complete S, O and unresolved
(U) rules. Our main comparison starts with D=S, excludes the 939 files
with no earlier tracks and asks if P still gives S. Its 324 losses
span 190 of 771 recorder-days and 497 of 10,861 focal tracks. **318
became unresolved and six became O.** The losses partition as follows.

| Does X give S? | Does F give S? | Files that lose S at the start |
|---|---|---:|
| Yes | Yes | 154 |
| Yes | No | 125 |
| No | Yes | 44 |
| No | No | 1 |

A short history explains much of the risk. Requiring at least four earlier
tracks leaves 73 losses in 4,639 files. Omitting one place at a time
gives 4.61–7.49% for the original 5.33%, omitting one UTC date across
all places gives 5.15–5.39%. These are exact checks on this catalogue,
not confidence limits on a population.

**Keeping unresolved days makes a large difference.** Across *all*
8,742 files including empty histories, requiring S loses 1,263 and gains
28 when D is replaced by P. Rejecting only O, as in the main screen in
the [guide](../../tools/whale-minutes.md#use-it), loses just 11 and
gains 64. Hiding only the focal file loses 270 S files and gains 10.
In a post hoc check excluding days with only one file with tracks,
102 of 6,851 S files still lose the label when removed.

In 2,857 files two or more tracks meet the planned pace and fit rules.
Below are file counts and the median within-file spread from fastest to
slowest inter-click interval. The median barely moves. This comparison
does not require simultaneous tracks and cannot test shared pace.

| Admission | D | X | F | P |
|---|---:|---:|---:|---:|
| S only | 2,330 · 87 ms | 2,296 · 87 ms | 2,291 · 87 ms | 2,068 · 86 ms |
| S or U | 2,808 · 85 ms | 2,810 · 85 ms | 2,816 · 85 ms | 2,828 · 85 ms |

## Checks and limits

- P uses the recorder's UTC start date and requires a previous file's
  start plus reported seconds plus one second to be no later than the focal
  start. Using 60 seconds changes no P label. Reported seconds count
  finite noise observations, so [we also required](clock-note.md) at
  least 20 minutes between starts. Eight P labels change and the main
  count becomes 322/6,073. Also excluding the focal UTC hour changes
  623 labels relative to P and gives 272/5,453.
- Every 8 kHz case remains unresolved. Flipping the first pulse flag
  in each focal file changes neither X nor P. With the other fields fixed,
  erasing a single mark in the file can remove S in 245 files, adding one
  can confer S in 386. These are separate perturbations and say nothing
  about the actual error rate.
- All observations are reused. A new implementation checks arithmetic
  only. Track detection, instrument calibration and the selection of hours
  in [the original tables](../../tools/whale-minutes.md#what-the-tables-cannot-say)
  remain retrospective. A better forecast test needs candidate times
  fixed without seeing which files will yield tracks, plus independent
  species evidence available before the prediction. No whale, recipient,
  missing call or communicative response is identified.

## Reuse and reproduce

From the repository root with Python 3.12 and the standard library:

```sh
d=experiments/day-at-start
python3 -I "$d/check.py"
python3 -I "$d/screen.py" | diff -u "$d/result.txt" -
python3 -I "$d/screen.py" --history > ../whale-day-history.csv
python3 -I "$d/screen.py" --csv > ../whale-day-audit.csv
```

The independent [SQLite check](check.py) reads the compressed tables
directly. It adds integer margins (20 times marked tracks minus three
times all tracks) over a self-join on recorder and date. Read each row
as eligible files, lost files, their tracks, affected recorder-days,
then losses missed by both separate checks. It gives
`P 6080 324 497 190 154`, the same for P60, then
`P20 6073 322 495 189 153` and `PH 5453 272 451 114 144`.
It checks strict admission only. The analyst knew the main counts
when writing this second computation.

Join **recorder and recording together** as strings. The history export
has P, number of past tracks, number of those marked, and the three
alternatives P60, P20 and PH. U includes no evidence, including no
earlier tracks. A missing key is outside this audit. Never treat the
presence of a row as an online signal. The full export includes future
information for diagnostics. The script verifies [all 66 files](inputs.sha256)
at [the pinned revision](https://github.com/DenisSergeevitch/whales2human/tree/f3593cc741d624427769a9f2f5d539c6aba4f3fb/experiments/whale-minutes)
before scoring. No external data download or manual choice is needed.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) are the work of
the University of New Hampshire and JASCO Applied Sciences, archived by
NOAA NCEI. We use only the derived tables of @lemonleks with track methods
of @abarsegov. Original terms remain in force. No audio or input rows
are redistributed. See also [the movement guide](../../theories/current/listener-summary.md).
