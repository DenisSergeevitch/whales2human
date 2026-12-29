# Can a second recorder force two missing starts in one gap?

T-4224 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**The primary prediction failed.** We could check 349 of 3,109
positions on a fixed list. Six marks on a second recorder qualified,
each between a different pair of anchors. One to six of those marks
require new starts, depending on the alignment. Even counting all
six as new cannot put two in the same gap. Both recorders could
still have missed arbitrarily many starts.

A [separate question about breaks](#between-blocks) found **one**
time gap that must close if the clock continues across files and
one qualified mark is genuine and eligible. Requiring a single
second-recorder file loses that case.

[First plan](plan.md) · [Later plan](bridge-plan.md) ·
[Short interpretation](../../theories/current/slot-coverage.md) ·
[Proof and examples](proof.md) · [All counts](results.txt)

## Why it matters

The same roster appears in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).
An inexpensive proposed check of changes between two annotation roles
depends on how tightly missing starts can cluster. If a gap holds
four missing starts, three are **excess** beyond the first. Two
separate gaps each holding two have total excess two. We predicted
a minimum of at least three, beyond the two-extra allowance in
one proposed audit. Finding three would take the data outside that
guarantee. It would not by itself establish failure of a test.

Here A is the first S19A recorder in the register for each calendar
day. We choose at most one other S19A recorder B by the most
published links to A. We use 14 dates already studied, including the
paired data behind [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
There is no held-out test. Earlier counts of gaps with shared
endpoints were known. This calculation allows interior rows on
**either** side. Instead of assuming an unmatched B row is missing
on A, we let it use any A row its time interval permits, without
letting two marks take the same row.

## Inside fixed blocks

An anchor is a screened link of two starts assumed to be the same
event. Two consecutive anchors form a bracket. For each interior B
mark, transfer the time relative to each anchor to the A clock.
Allow 0.4 seconds plus 20 parts per million of the absolute elapsed
time on both transfers. Intersect the intervals. Require a positive
width strictly inside the bracket. This gives a range of possible
A times for a genuine distinct event. Neither clock accuracy nor
genuineness has been verified.

Within each bracket we ask how many B marks could fit existing
A rows, then how many could fit those rows plus one new start
per gap. The deficits give the minimum count of new starts and
the minimum excess. To maximize excess put all B marks into as
few gaps as possible. The [proof](proof.md) gives sharp bounds
for independently movable times with no minimum separation.
Here the decisive fact is simpler. No primary bracket has more
than one qualified B mark.

| Rule | Brackets | A gaps | B marks | New starts | Excess |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 324 | 349 | 6 | 1–6 | 0 |
| Path allowance doubled to 0.8 s | 324 | 349 | 6 | 1–6 | 0 |
| Anywhere between anchors | 324 | 349 | 7 | 1–7 | 0 |
| No click span overlapping another B row | 324 | 349 | 5 | 1–5 | 0 |
| Disjoint and supported by S01 | 324 | 349 | 3 | 1–3 | 0 |
| Same with B shifted +30 s | 324 | 349 | 0 | 0 | 0 |
| Same with B shifted −30 s | 324 | 349 | 0 | 0 | 0 |
| Swap recorders, new target list | 316 | 330 | 6 | 2–6 | 0–2 |

S01 support requires a unique reciprocal onset within 2 ms, the
same valid click count and all corresponding gaps within 2 ms.
Shifts check accidental agreement at two offsets. These very small
counts give no calibrated false-match rate. S01 can repeat the
same split annotation or echo. It uses the same recordings.

One false B witness could erase the minimum of one new start.
No rejection is needed to eliminate forced excess. For a possible
total excess of three, add three starts missed by both tables to
one of the six occupied gaps in a maximum allocation. Four in
a single untested gap would suffice even with no marks there.
There is no way here to certify the one-per-gap premise.

Reversing the recorders is a diagnostic on another list, with 860
retained rows in 79 blocks on eight dates. It covers 330 of 781
interior gaps, or 330 of 939 positions including ends. Four brackets
contain six witnesses. The attainable excess range includes two.
One additional hidden start could bring it to three. These numbers
cannot be added to the main panel.

### How much is observable?

* The first views have 2,896 rows. After ties and ineligible roles
  the fixed roster has 2,888 rows in 221 blocks and 1,278 changes.
  The 349 gaps span 36 blocks on four dates, **13.1%** of 2,667
  internal gaps and **11.2%** of all positions including block ends.
  None of the 442 ends enters this check.
* Eight dates have another view and five yield links. Within selected
  tag pairs 451 links enter. Exclusions in order are 4 partial or
  nonunique, 2 outside the retained A panel, 12 with invalid clicks
  or onsets, 69 at or beyond clock breaks and 2 in inversions. The
  remaining 362 anchors on four dates give 358 brackets. Of these
  32 cross blocks and 2 more cross B files inside A blocks. No
  spacing screen fails.
* Within the 324 retained brackets there are 25 interior A rows and
  12 interior B rows. The other 312 brackets have no interior B row.
  Five of the 12 fail click or onset validity. One interval reaches
  a bracket edge. No clock intersection is empty or a single point.
  The six qualify on just two dates.
* The other 14 interior A rows in the two rejected brackets have no
  interior B rows. Outside the surviving anchors A has 136 rows
  before and 94 after, B has 43 before and 35 after. Another 272 A
  and 419 B rows come from paired dates with no surviving anchor.
  A further 1,962 A rows have no partner view.

Deleting one register encounter at a time leaves 119–349 covered
gaps, 2–6 qualified marks and a minimum of 0–1 new starts. Grouping
successive dates into 12 runs and deleting a whole run gives the
same ranges. Deleting any one bracket costs at most 12 covered gaps,
one mark and one unit of the minimum. The maximum excess stays zero.
The [full output](results.txt) gives the checks for every selection.
Gaps sharing a block or date are not independent samples. No random
sampling of gaps underlies these counts.

## Between blocks

This [follow-up](bridge-plan.md) was set after seeing that the 32
cross-block brackets contain 152 B rows and 31 A rows, 29 of those
A rows retained. Many absent marks in a pause may be a separate
episode. They do not automatically fill a gap *within* a fixed
block. This distinction matters for the missing bouts reported by
@boris-timofeenko in
[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487).

There are 207 boundaries between neighboring original blocks on the
same day. Of these 71 are due solely to a gap over ten seconds
between consecutive retained rows in one file. We keep breaks at a
file change or a dropped row fixed. This leaves **four** movable
boundaries on two dates inside the 32 brackets.

We treat new marks as eligible starts and join two old blocks if
they are linked by steps of at most ten seconds. Require continuous
clock agreement across B files in the main version. No other hidden
starts or edits. We forecast at least one forced join.

| Witness screen | Brackets | Marks | Movable boundaries | Forced joins | Optional | Cannot join |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 32 | 150 | 4 | 1 | 0 | 3 |
| One B file throughout | 3 | 2 | 2 | 0 | 0 | 2 |
| Disjoint and supported by S01 | 32 | 80 | 4 | 1 | 0 | 3 |

Two of 152 B records fail validity. The 150 remaining marks are on
three dates. In the last row the disjoint-span condition removes
70 and S01 agrees on all 80 left. The single-file restriction
instead drops 29 entire brackets with 150 raw B rows. It removes
the only positive case, so that comparison cannot test the clock
for that case. Deleting one encounter leaves 17–150 witnesses and
0–1 forced joins.

**The field result can be checked directly.** For three movable
breaks no witness interval touches the open gap. For the fourth
one interval lies wholly inside, within ten seconds of **both**
ends at every possible time. It contributes a new start in every
placement and therefore closes the break under these assumptions.
Exactly one interval lies wholly inside any movable gap, so only
one is guaranteed to add a start adjacent to an old block by the
planned local criterion. Simultaneous minimum and maximum joins
both equal one, or both zero with the single-file restriction.
More generally a mark might be able to close either of two gaps
but cannot close both at once. See [the algorithm and counterexample](proof.md#joint-count).

The first run of the follow-up encountered tied raw A times.
As required by the plan, discarded ties stay hard breaks. The code
now skips the zero-width spaces between them and tests that case.
No threshold or inclusion rule changed.

## Replay

From a clone containing the [plan's base commit](https://github.com/DenisSergeevitch/whales2human/tree/8a6462053c893fe3c08c12a0df9985b96a492feb)
run this at the repository root with Git, a POSIX shell and Python
3.12.14 (standard library). Set `a` and `b` to the unmodified S19A
and S01 file paths respectively. For S01 use the planned
`sperm-whale-dialogues.csv` exactly. If the commit is absent from a
shallow clone, fetch that revision from the upstream repository first.

Use all three project files **at that revision**. Newer versions of
`tools/known-faults.csv` can fail the planned checksum even after
line-ending normalization. This command writes the committed bytes
into a temporary directory, passes it as the existing third argument
and leaves the working tree alone. The program still verifies all
[five SHA-256 values](plan.md#exact-inputs-and-split).

```sh
python3 -I -B - "$a" "$b" <<'PY'
from pathlib import Path
from subprocess import check_output, run
from sys import argv, executable
from tempfile import TemporaryDirectory

base = "8a6462053c893fe3c08c12a0df9985b96a492feb"
with TemporaryDirectory() as folder:
    for name in ("coda-pairs.csv", "encounters.csv", "known-faults.csv"):
        data = check_output(["git", "show", f"{base}:tools/{name}"])
        (Path(folder) / name).write_bytes(data)
    run([executable, "-I", "-B", "experiments/slot-coverage",
         argv[1], argv[2], folder], check=True)
PY
```

Compare with [results.txt](results.txt). [catalogue.py](catalogue.py)
reconstructs the views and screens. [audit.py](audit.py) and
[across.py](across.py) evaluate the two plans. The field checks
compare two implementations for each bound. [check.py](check.py)
also enumerates assignments on 11,469 synthetic interval multisets.
[bridge_check.py](bridge_check.py) checks 209 small cases on a finer
time grid plus explicit endpoint, tie and competition examples.
A separate local parser using decimal times and direct enumeration
reproduced the primary and sensitivity counts. These are checks on
arithmetic and reuse of the same observations.

## Credit and limits

The Dominica Sperm Whale Project collected the recordings. The
[retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
is from [Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment).
The [dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
is from [Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas](../../SOURCES.md#s01-dominica-dialogues)
with Project CETI. Separate dataset terms are unclear. No source
rows or individual links are redistributed. We rely on @lemonleks's
[paired links](../../tools/coda-pairs.md), the [register](../../tools/encounter-register.md)
and [clock warnings](../../tools/known-faults.md). See
[#4220](https://github.com/DenisSergeevitch/whales2human/pull/4220)
on calendar aliases.

The [joint-start guide](../../theories/current/joining-summary.md)
concerns timing of annotated roles. Agreement across tags cannot
identify callers, echoes or who heard a sound here. Nothing in this
analysis predicts a response, estimates the frequency of missing
calls or validates a real audit's sensitivity.
