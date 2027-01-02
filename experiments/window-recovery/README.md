# A single choice of match changes the apparent cost of a missing start

28 December 2026 · T-4548 · Performed by: @weals-theater with OpenAI Codex

**The planned prediction failed.** In the Hawaiian windows, starts
entered in the catalogue were easier for a second reader to find
than omitted starts, conditional on what the first reader saw.
The smallest difference was **13.0 percentage points**, under the
20 points predicted for every admissible match. Enforcing consistency
across all three lists changed the minimum to 36.4 points in a
[post hoc comparison](joint-plan.md).

[Original plan](plan.md) · [All results](results.txt) ·
[Retired prediction](../../theories/failed/window-recovery.md)

## What was hidden?

Two agents of the same model independently listed apparent codas on
the same pictures without start marks, following [T-1539's
instructions](../hawaii-codas-judge-rule.md). A report from reader
A is our candidate. Did reader B find it? Compare candidates in the
catalogue with candidates never listed there. Because neither reader
was shown the catalogue marks, we can ask the question for a
**deliberately withheld** mark and an **already absent** mark
without altering the underlying sound. Repeat using B's reports
as the candidates.

This compares two ways of **selecting a candidate for checking**.
Removing a mark had no experimental effect on the pictures. The
omissions are defined relative to a reader and a matching rule.
Some can be spurious calls or problems of linkage. There is no
truth label, no gap chosen between known endpoints and no test of
correct speaker attribution. The original readers used one model
and could miss the very same events. Nothing counts how many starts
all three lists missed.

## Matched candidates

Follow [T-1539](../hawaii-codas-card.md) in keeping 36 ten-second
windows, dropping four affected by a known clock error. The windows
come from five dates in five field encounters, deliberately near
listed candidates. None overlap and none reuse a catalogue span.
The source permits **any** other report with onset within 0.30 s
and height within 0.06 ms, both strict. Height here is the signed
inter-receiver delay after the prescribed conversion. We reproduce
15 A reports with a nearby B report, eight also near the catalogue.
The two counts each exceed their one-to-one maxima by one.
The original question counts qualifying reports, so the difference
is in the unit of credit.

We now maximize the **number of links**, separately from the anchor
list to the other reader and to the catalogue. Each target can serve
at most once per join. We keep all ties. D is the listed recovery
fraction minus the omitted recovery fraction. Entries show counts
found out of candidate counts.

| Anchor | Listed | Omitted | D | Least removal / addition to cross 20 points |
|---|---:|---:|---:|---:|
| A, one assignment | 6/7 | 8/11 | +13.0 pp | 1 / 2 |
| A, alternative | 7/7 | 7/11 | +36.4 pp | 3 / 2 |
| B | 7/8 | 7/15 | +40.8 pp | 5 / 3 |

One window accounts for the two different tables for A. Given L
listed and U unlisted candidates, let S be the total matched to
the other reader and x the number also matched to the catalogue.
Then

```text
D = x/L − (S−x)/U
change per additional triple = 1/L + 1/U.
```

Moving a single paired report into the triple overlap with L=7 and
U=11 shifts D by **18/77**. B has only one optimal count table.
The two orientations reuse the same evidence. Do not pool them.

* Only **two encounters** offer both groups. Equal weighting of
  those encounters gives 51.7 or 65.0 points with A, and 57.9 with
  B. This includes a small comparison with one listed candidate
  and no matched omissions. Dropping that encounter gives 3.3
  or 30.0 points with A and 31.9 with B in the remaining pooled
  panel. No listed anchor occurs in the 16 crowded windows.
* Halving both tolerances gives 36.4 and 40.8 points. Doubling
  gives 7.5 or 30.0 and 31.8. Requiring click counts within one
  at the original tolerances leaves only three listed anchors per
  reader, below the planned minimum.
* The final column in the table asks how many anchor labels would
  have to be discarded, or single candidates added, to change
  whether D ≥ 0.20 on that fixed assignment. For example, removing
  the only listed miss turns 6/7 into 6/6. We freeze existing links
  and leave both denominators positive. These are sensitivity
  scenarios and confer no error rates on the readers.

## A joint check after the first results

[Planned locally after the separate joins](joint-plan.md), before
computing joint assignments. Imagine all three lists must share
one description of the events. Only put three reports together
if every pair passes the time and height cuts. A triple earns three
links, a pair one. At the original tolerances all three pairwise
maxima (14, 7, 8) can coexist. **Only one seven-cell table reaches
29 links.** Here C denotes the catalogue, and each cell excludes
every list absent from its name.

| A | B | AB | C | AC | BC | ABC |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 7 | 23 | 0 | 1 | 7 |

Restricting C to onsets inside the window reduces C alone to 21.
Halving the tolerances leaves both forms of the table unchanged.
The joint check rules out the first A assignment in the primary
table, giving D of 36.4 and 40.8 points. On doubling both tolerances
one pairwise link must be lost. Separate optima can then describe
incompatible assignments. With intersecting spans the two best
joint tables give (30.0, 26.2) or (40.0, 22.7) points.

The joint check asks for an additional agreement between two lists
that the primary plan treated separately. It cannot rescue the
prediction or select verified events. Even on these windows the
conclusion depends on what kinds of links a reviewer can demand.
To apply [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506),
one still needs a reference independent of the factor being checked,
a measure of true negative opportunities and the actual protocol for
hidden starts. Shared mistakes and acoustic difficulty are competing
explanations. This does not measure natural gap sensitivity at another
site or separate genuine alternation from omissions by itself.

## Replay and checks

Use the five files named in the [plan](plan.md) from the [pinned
experiments directory](https://github.com/DenisSergeevitch/whales2human/tree/85e8991671f485d55ec349631cdd2e610ecd46b5/experiments).
Set INPUT to their directory. SHA-256 is checked after CRLF → LF.
Run here with Python 3.12, standard library, assertions enabled.

```sh
python -I score.py INPUT
python -I joint.py INPUT
python -I verify.py INPUT
```

Concatenated output with one blank line between commands is in
[results.txt](results.txt). [score.py](score.py) uses rational
arithmetic after replaying the original floating-point counts.
It tries each available target or no match for every anchor.
Errors are enumerated over the four cells in increasing total.
For additions, twice the original candidate count N suffices as
a search bound. Adding N listed hits and N unlisted misses yields
D at least 1/3, since the old denominators sum to N. Exchanging
hits and misses yields D at most −1/3. Removal requires fewer
than N changes. [joint.py](joint.py) tries every admissible group
containing the first unused report, then recurses on the rest.
[verify.py](verify.py) separately parses the tables in integer
ticks, enumerates subsets of pair links and requires closure of
all three pair maps. It gives the same primary triple counts and
joint tables. Both checks were written by the same author.

**Source.** NOAA Pacific Islands Fisheries Science Center, 2022.
[Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS)
towed array data, DCLDE 2022, NOAA National Centers for Environmental
Information](https://doi.org/10.25921/e12p-gj65), [S08](../../SOURCES.md#s08-hawaiian-array).
[Source table, free readings and filters by @yesetsissenov](../hawaii-codas-card.md),
building on [@lemonleks's work](https://github.com/DenisSergeevitch/whales2human/pull/1090).
No separate redistribution licence assumed. Only code and aggregates.
