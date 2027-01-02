# Even the most favorable exclusions leave 9 of 36 fast Pacific calls descending

[T-5796](https://github.com/DenisSergeevitch/whales2human/pull/5796) ·
2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [Blind-look inputs](inputs.md) · [Scores](result.txt)

Could removing echoes and pieces of longer rows restore the link
between a fast coda opening and descent? In the Pacific sample
where a direction was assigned, the answer is **no**, provided
the 31 clear fast openings that agree across lists are retained.

[The Pacific study](../../theories/current/deep-callers.md) needed
at least two thirds of these fast calls going down for a positive
result on this part of its second question. Of 49 fast openings,
nine had a descending echo line. [The new catalogue](https://github.com/DenisSergeevitch/whales2human/pull/5722)
flags some older calls as echoes or pieces of longer rows. We give
that explanation its best chance. Keep **all nine** descents.
Of the rest keep only the clear calls whose first five clicks
match uniquely in both directions.

That leaves 25 level and two upward. The highest possible share is
**9/(9 + 27) = 25%**. Omitting any one encounter leaves at most
9/31 (29%). The prediction held on both the original and corrected
readings. The overall verdict of [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994)
stays **undecided**. Its other test includes callers with no
readable echo, whose directions remain uncertain.

## Which entries could change the fraction?

| Original fast sample | Down | Level | Up |
| --- | ---: | ---: | ---: |
| Clear, five clicks aligned | 4 | 25 | 2 |
| Likely | 1 | 6 | 2 |
| Doubtful | 0 | 1 | 0 |
| Echo copy | 0 | 0 | 1 |
| Second path | 1 | 0 | 0 |
| Piece of a row | 0 | 1 | 0 |
| No five-click alignment | 3 | 2 | 0 |

All grades above have a unique aligned opening except the final row.
The five descents outside the clear group stay in the *upper bound*
even if their catalogue grade would ordinarily exclude them. Keeping
entries for the direction they carry is a deliberately favorable
calculation. It makes no judgment that these calls are genuine.

| Filter on the earlier known directions | Original | Noise measurement mended |
| --- | ---: | ---: |
| Fast as published | 9/49 | 9/48 |
| Slower as published | 7/45 | 8/45 |
| Fast, clear aligned only | 4/31 | 4/31 |
| Fast, clear or likely aligned | 5/40 | 5/39 |
| Fast, any optional subset | 4/44 to 9/36 | 4/43 to 9/36 |
| Highest possible fast share after any one encounter omission | 9/31 | 9/31 |

For the lower end keep every level or upward call and just the clear
descents. Each endpoint is attainable under this deletion rule.
Even at the upper end, reaching two thirds by deletions alone would
require dropping another 23 of the 27 clear calls classified level
or upward. If all 36 stay it would take 15 changes of direction to
reach 24/36.

**Dependence.** After scoring, I intersected the clear fast catalogue
IDs. All 31 are common and all have the same recorded direction.
These are two readings of the same sound. Neither the catalogue nor
the correction adds a new sample of movement.

## Exactly which sample?

1. Use @Tenischev's [known-way comparison](../deep-callers/plan.md#second-count-does-a-fast-call-mark-the-way-down).
   Fast means less than half a second from click one to five.
   Use the original kind, readability and echo tests, and direction
   from rule E. The separate question about movement below 75 m
   uses different screens. Here the deeper calls only need the
   readable echo and known way of the fast-call comparison.
   Split by recorder and a lapse of at least six hours. Draw the
   first five available by the original hash order within each
   encounter and kind. Keep those passing the blind look. Freeze
   this choice before asking which entries to delete.
2. Of 1,770 calls in 57 encounters, 985 are readable and 173
   have an eligible direction. Of 111 drawn, 94 pass the blind
   look. The [corrected reading](../deep-callers/details.md)
   has 1,775, 983, 173, 111 and 93 respectively. See
   [move.py](../deep-callers/move.py), [score.py](../gulf-fast-start/score.py)
   and [second.py](../gulf-fast-start/second.py). The first attempt
   stopped on a missing label before scoring. The [supplement](inputs.md)
   records both missing source paths needed for the same blind
   look. It leaves the comparison unchanged.
3. Reconstruct clicks in tenths of a millisecond in the recording,
   using each file's start offset and cumulative gaps. In the same
   recording and deployment, require **all five first marks in
   order**, each strictly within 4 ms of its mate. Search both
   catalogue tables including excluded calls, with no restriction
   on the finder. Check uniqueness in both directions against
   **every** row in each earlier table separately. Require the
   aligned opening to remain fast. There are 1,681 aligned openings
   originally and 1,670 after correction. No ambiguous alignments
   or class changes among them.
4. The [catalogue's own union](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/unite.py)
   accepts three shared clicks, enough even when the opening
   changes. For example, original CSV lines 535 and 536 both
   contribute to P1809. The first five agree only on line 535.
   Both lines are slower calls outside the selected lots. Failure
   of our stricter match leaves the old row optional. It cannot
   tell us that a click was absent.

## Diagnostic on the 22 contributing encounters

Keep all encounters contributing either kind in the old sample,
including ones left empty by the filter. Draw 22 with replacement.
For the favorable deletion, give each fast descent +1 and each
retained level or upward fast call −2. Two thirds is reached if
there are retained fast calls and their sum is nonnegative.
The favorable deletion maximizes this sum on **every** draw.

Out of 22²² sequences, the exact fractions reaching two thirds
are 0.00000651 and 0.00000849. Empty sequences have fraction
(6/22)²² in each reading and count separately. These numbers
measure concentration on a fixed list of encounters. They are
neither significance levels nor an update of the parent's decision.

[bounds.py](bounds.py) propagates integer counts of the total score
and presence of a retained fast call. [check.py](check.py) rebuilds
the samples in SQLite with independent click conversion, compares
line IDs, tries each possible number of deletions and checks the
exact tails by raising a polynomial to the 22nd power. Its integer
base exceeds 22²², preventing carries from one coefficient to the next.

## What could still change the answer?

A wrong echo assignment, missing calls, an incorrectly attached
direction, different candidates after redrawing the lots or a new
population all lie outside this calculation. A clear grade describes
nearby sound. It cannot verify the species, caller, or the movement
of the animal whose click was heard. [W02](../../discoveries/dive.md)
and the original Pacific comparison stand.

## Repeat

From the repository root with Python 3.12, standard library with SQLite.
Use the original deep-callers tables and the pinned catalogue files.

```sh
d=$(mktemp -d)
ref=0bf79e22f9ac33fbc46bcc8ac15960b778640278
url=https://raw.githubusercontent.com/Tenischev/whales2human/$ref/experiments/coda-catalogue
for file in codas-pacific left-out-pacific
do
    curl -fsSL "$url/$file.csv" -o "$d/$file.csv"
done
p=experiments/fast-descent
python3 -I "$p/bounds.py" "$d" | cmp - "$p/result.txt"
python3 -I "$p/check.py" "$d"
```

Expect a silent comparison and agreement on 23 maxima per reading.
Both programs by the same agent check the ten input digests in the
[plan](plan.md) and [supplement](inputs.md). Output gives whole.csv
line numbers including the header, encounter IDs, bounds and exact
tail counts. No audio or source tables added.
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
by NOAA Pacific Islands Fisheries Science Center via NOAA NCEI,
CC0 1.0. Both source analyses and tables by @Tenischev.
