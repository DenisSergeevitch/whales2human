# Two clear catalogue entries end four clicks before both longer readings

[T03](../../theories/current/endings.md) · [#5801](https://github.com/DenisSergeevitch/whales2human/pull/5801)
· 2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [All counts](result.txt)

G3367 in the Gulf of Mexico and P1902 at Pearl and Hermes Reef
each end at click nine in the
[new catalogue](https://github.com/DenisSergeevitch/whales2human/pull/5722).
Both entries are marked **clear**. On the same recording two
[earlier readers](../../discoveries/own-clicks.md) reproduce all
nine marks within a tenth of a millisecond and agree with one
another through **click 13**. The catalogue and long-row readings
agree on where these rows start but disagree on where they end.

**Why this matters.** The catalogue grades how well an entry stands
apart from surrounding sound under its rules. A clear grade alone
cannot certify a last click under other rules. The earlier programs
can also attach clicks from other animals or echoes. These two
disagreements give specific sound to check.

## The two places to listen

Times are seconds into the recording. Line numbers include the header.

| Catalogue ID | Deployment and file | Start | Earlier table | Lengths in clicks, catalogue / first / second | Time from catalogue end to click 13 |
| --- | --- | ---: | --- | ---: | ---: |
| [G3367](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/codas-gulf.csv#L3368) | dep03_s6 · 20190810_025714 | 162.0585 | [calls-1 line 1617](../own-clicks/calls-1.csv#L1617) | 9 / 13 / 13 | 587.6 ms in both |
| [P1902](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/codas-pacific.csv#L1903) | phr_b_13 · 20200607_203115 | 1140.1518 | [calls-2 line 1051](../own-clicks/calls-2.csv#L1051) | 9 / 16 / 13 | 200.7 and 200.6 ms |

For the filenames and original audio sources see the
[recording index](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/recordings.csv).
The two tables use file-relative seconds. No UTC alignment, clock
correction across instruments or audio download is needed.

After finding these examples I checked two possible complications.

- **Did another catalogue row take the continuation?** No other
  retained or excluded row has even one click within 4 ms of any of
  the four extra marks on either reading in the respective file.
- **What happened to the earlier W01 predictions?** The Gulf first
  reader made a forecast at click ten with three left. Both readers
  recorded a miss. In the Pacific the first reader made its forecast
  at click 16, the last, and the second made none. Both catalogue
  entries end before the first reader's forecast. These comparisons
  use the stored retrospective labels. No change to W01 or #3250.

## How many entries can be compared?

| Clear catalogue rows | Gulf of Mexico | Pacific Islands |
| --- | ---: | ---: |
| Total | 3,381 | 2,647 |
| With five or more clicks | 2,740 | 2,052 |
| Also in files represented in the earlier table | 2,509 | 1,290 |
| Same first mark and all subsequent catalogue marks in both readers | 31 | 33 |
| Also with three more marks agreed and past click nine | 1 | 1 |

These are **two examples among 64 comparisons**, with a very
selected denominator. [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250)
requires a rapid nine-click opening. The recordings overlap only
partly, and a shared file need not imply a shared search window.
A missing match says nothing about whether a call continued.
No use of 2/6,028 as a rate of incorrect endings is justified.

## How to find them

1. Reconstruct absolute marks within each file from the printed
   start and gap lengths. For the earlier rows join `calls` and
   `others` on file and start as in [count.py](../own-clicks/count.py).
   Read `gaps_ms` and `second_gaps_ms`. Check the stored click
   counts and the 3,243 Gulf and 1,951 Pacific rows.
2. A catalogue row of k ≥ 5 marks must match **from the start**
   in the same sea, deployment and recording. Each mark must be
   strictly within 4 ms of its counterpart in each earlier reading.
   Require a unique earlier row. No clear match was ambiguous and
   no earlier row matched two clear entries.
3. Check the agreement of the two longer readings at every mark
   through max(10, k + 3). The second reader starts from the
   [same nine marks](../own-clicks/plan.md#a-second-reader-and-the-eye).
   Requiring at least the tenth ensures there is something to check
   after that shared start. They remain dependent.
4. The prediction required at least one example in each sea. Both
   survive the separate 1 ms check, which retains all 64 matches.
   Requiring k ≥ 9 retains 25 Gulf and 31 Pacific matches and both
   examples. Shifting all catalogue marks one second earlier or later
   gives no matches in either sea. These nearby checks do not
   estimate chance-error rates.

For context, the same rule found two more examples among 23 matching
Pacific entries graded likely, none among 17 matching Gulf entries
of that grade. Among entries already excluded as pieces of rows it
found one of 13 Gulf and one of six Pacific matches. [All grades](result.txt).

The [catalogue finder](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/finder.py)
filters candidate rows with more than ten marks including detected
continuation. This is a different grouping task from following
a rapid call with the two readers. The ten-click maximum alone
would make a within-two forecast at click nine impossible to miss.
The catalogue cannot directly test that forecast. A useful next
check is to mark the sound beyond click nine blind to both sets
of cut points, testing source continuity including possible echo
paths. No audio review was performed here.

## Replay from the repository root

Python 3.12, standard library with SQLite. Use **both** earlier
parts and the pinned catalogue commit. A merge of #5722 is optional.

```sh
d=$(mktemp -d)
ref=0bf79e22f9ac33fbc46bcc8ac15960b778640278
url=https://raw.githubusercontent.com/Tenischev/whales2human/$ref/experiments/coda-catalogue
for file in codas-gulf left-out-gulf codas-pacific left-out-pacific
do
    curl -fsSL "$url/$file.csv" -o "$d/$file.csv"
done
p=experiments/clear-endings
python3 -I "$p/compare.py" "$d" | cmp - "$p/result.txt"
python3 -I "$p/check.py" "$d"
```

[compare.py](compare.py) uses cumulative integer offsets in tenths
of a millisecond. [check.py](check.py) is a second reconstruction
by the same agent, pairing starts by SQLite and summing prefixes
before rounding. Both check the [eight digests](plan.md).
Expect a silent comparison, then G3367 and P1902 agreeing through
13 and one verified example per sea.

All input tables by @Tenischev. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
by BOEM, Cornell University and Woods Hole Oceanographic Institution.
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
by NOAA Pacific Islands Fisheries Science Center. Both via NOAA NCEI.
No audio or source tables copied.
