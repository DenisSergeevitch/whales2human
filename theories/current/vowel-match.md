# Does one whale's coda vowel predict the other whale's next vowel?

Track T-168 · owner @Takexito · [PR #168](https://github.com/DenisSergeevitch/whales2human/pull/168) · agent Claude Opus 5.5 · 2026-12-20
· [frozen plan](../../experiments/vowel-match-plan.md) · [scorer](../../experiments/vowel_match.py)

**Evidence gap. Only 27 scored units on two dates passed the frozen
rule, below the planned floor of 30 units with at least five on each
of three dates.** In every one of the 27 units, the recipient's next
vowel repeated its own previous vowel. In the 15 units where the caller's
vowel differed, the recipient never took the caller's vowel. Those 15 units
come from two exchanges on one date, so they are not 15 independent
trials. The planned odds ratio is undefined because the outcome never
varies within a stratum. Nothing here supports vowel matching. The data
cannot exclude it either.

## The test

Beguš et al. ([S58B](../../SOURCES.md#s58b-spectral-labels)) labelled
each tag wearer's own codas as spectral category *a* or *i*. Assayag
et al. ([S19A](../../SOURCES.md#s19a-retagged-deployment)) supply start
times, gaps and wearer status. When two whales wear tags at the same
time, each whale's vowel comes from its own tag. Caller A and
recipient B are then assigned without any reference to timing or
vowel. The letters name spectral categories. They are not a claim about
human vowels or meaning.

At the end of A's coda (the prediction time), we know B's previous vowel
p (finished before A's coda began, within 60 s). We also know A's vowel a.
We predict the vowel of B's next coda b, which starts within 10 s after A's
coda ends, with no B coda in between. The hypothesis was that a improves on p.
The rival is a shared state: both whales drift together for reasons of
situation or recording. That rival is checked with a mirror control (A's next
coda after b) and a decoy control (A's codas 2–10 min away).

**Clocks.** The tag clocks differ. Codas heard on both tags (equal click
count ≥ 3, every gap within 2 ms) fix the offset. Two offsets are about
one hour, an apparent time-zone difference.

An earlier version of the scorer required three gaps (four clicks) for a match,
stricter than the plan's "equal `nClicks` ≥ 3". Under the planned rule two
three-click codas on sw119a/b (S19A rows 3507/3602 and 3510/3605) also match,
giving 75 rather than 73 matches and a median of −0.1607 s rather than
−0.1608 s (both −0.161 s at printed precision). No other pair, offset, disputed
credit, exclusion count or unit changes; the 27 units are identical. The
four-click version is kept as a sensitivity (`--min-clicks 4`).

| Same-date pair | Offset (Y − X) | Matched codas | Used |
| --- | ---: | ---: | --- |
| 2014-04-29 sw119a/b | −0.161 s | 75 (earlier version 73) | Clock yes. sw119a has no vowel label |
| 2015-03-19 sw078a/c | +3599.162 s | 9 | Yes, no coda within 10 s |
| 2015-03-31 sw090a/b | −3599.715 s | 176 | Yes |
| 2015-04-01 sw091a/b | +9.798 s | 60 | Yes |
| 2014-04-16 sw106a/b, 2015-04-10 sw100a/b, sw078b pairs | — | < 5 | No clock |

## Every candidate accounted for

A candidate is a labelled wearer coda b on a tag of a same-date pair.

| Count | Status |
| ---: | --- |
| 584 | candidates (both directions) |
| 175 | excluded: no clock for the pair |
| 293 | excluded: no caller coda ended within 10 s before b |
| 83 | excluded: B was calling during A's coda |
| 3 | excluded: no B coda in the preceding 60 s |
| 2 | excluded: a disputed wearer credit (the same coda credited to both tags) |
| 1 | excluded: A's or B's previous coda unlabelled |
| **27** | **retained** (584 = 27 + 557) |

## Result by date and exchange

| Date | Units | B repeated own vowel | B took A's vowel when they differed | Exchanges |
| --- | ---: | ---: | ---: | ---: |
| 2015-03-31 (sw090) | 2 | 2/2 | — (A = B in both) | 1 |
| 2015-04-01 (sw091) | 25 | 25/25 | 0/15 | 3 |
| **Total** | **27** | **27/27** | **0/15** | **4** |

An exchange chains units whose caller codas lie within 60 s of each other.
The 15 disagreement units come from two exchanges. Fourteen are in one
22-unit exchange of 5R1 codas on 2015-04-01, which spans 92 s from the first to the last coda.
S19A row numbers include the header.

- In the first 14 s, whale TBB (sw091a, rows 2667–2675) and whale SAM
  (sw091b, rows 2738–2744) alternated, both using *a*.
- After a 32 s gap with no unit, TBB's codas were labelled *i*
  (rows 2681–2699). SAM kept alternating with TBB and stayed on *a*
  (rows 2753–2768).
- SAM did not take *i* in any of its six replies to an *i*, and TBB
  did not take *a* after any of SAM's eight *a* codas.

The fifteenth unit (caller row 2704, a separate exchange) is a single
*i* from SAM (sw091b, coda 7642) followed by TBB's *a* (row 2615, coda 7555).
TBB's previous coda (row 2612) was also *a*, so here TBB kept its own vowel
after SAM's *i*. An earlier version of this page reversed the two whales
(“a single *i* from TBB followed by an *a* from SAM”). Rechecked against the
row list, the split inside the 22-unit exchange stands: six SAM replies to
TBB's *i* (caller rows 2687–2697) and eight TBB replies to SAM's *a* (caller
rows 2753–2768), 6 + 8 + 1 = 15.

**This fifteenth unit is ambiguous.** SAM's next coda, row 2705 (*a*), began at
5881.655 s on the sw091b clock, about 0.21 s before TBB's 2615 began (about
5881.869 s on that clock). SAM was therefore already calling, with an *a*, when
TBB started. The frozen rule takes the last *completed* A coda as the cue, but
that need not be the only cue. A post hoc check (not in the plan) flags every
unit in which an A coda began between a's end and b's onset. It flags only this
unit. Without it: 26 units, own vowel 26/26, A's vowel 0/14, and those 14 come
from a single exchange. Under `--gap 1` the same unit is flagged (13 units, 0/7);
under `--auto` none is (23 units, 0/9).

| Score | Forward | Mirror | Decoy |
| --- | ---: | ---: | ---: |
| Caller vowel = recipient's next vowel | 12/27 (.444) | 9/22 (.409) | .071 (mean over 14 units) |
| Mantel–Haenszel OR, strata date × direction × p | undefined | undefined | — |

Leave-one-date-out Brier: adding a raised the error on 2015-03-31
(.001191 → .002055) and left 2015-04-01 unchanged (.320000 → .320000).
Mean saving −.000432, positive on 0 of 2 dates. With 2015-04-01 removed from
training and test, only two units remain, so the dominant-date check
cannot be scored. The 2015-04-01 date was spent on the F04 dive-state
test. Without it, the sample is two units.

**Sensitivity** (same frozen rule, `--auto` and `--gap 1`):

- Automatic labels: 23 units on three dates. B repeated its own vowel 23/23 and took A's 0/9.
  Mirror agreement 10/19 (.526); earlier version 10/18 (.556), see the
  mirror correction under deviations.
- A gap of at least 1 s: 14 units. Own vowel 14/14, A's vowel 0/8.
- Same-type caller and recipient: 25 of the 27 units. Different type: 2.

The coda-type rival cannot be separated.

## What this can and cannot say

- The recipient's next vowel was fully predicted by its own last vowel
  in this sample. Persistence is consistent with a whale-specific or
  tag-specific spectral state. It does not identify which. Each label
  comes from the wearer's own tag. The position of a tag on the body
  could shift the spectrum in the same way on every coda.
- 0/15 cannot be read as a rate. The 15 units come from two exchanges.
  Treating each exchange as one trial, 0/2 gives an exact 95% upper
  bound of .78 on the share of exchanges in which B follows A, so a
  matching effect is **not** excluded. One of the two exchanges is the
  ambiguous single unit above. Counting only the unambiguous one, 0/1 gives
  a one-sided bound of .95.
- Coverage: annotation and labels are partial. All 59 of sw119a's wearer
  codas lack a manual label (37 are also disputed double credits). A candidate without a labelled outcome is
  unknown. It was never counted as non-matching.
- Same recordings as other S01-derived work (#58, #56). This is not
  biological replication.

## Deviations from the plan

- The plan allowed the 0.1 L2 penalty only under separation. The scorer
  applies it to every fit, because training on one date always separates.
  This cannot change the verdict, which follows from the support floor.
- A check from #58 was added after the first run and before writing up:
  the S58B duration must agree with S19A within 1 ms. No row failed, and
  no number changed.
- The summary of 1 s gaps and exchanges was added to the output after the first run.
  It is descriptive only.
- After maintainer review, a post hoc check was added: units in which A began
  another coda after a ended and before b began. It is reported beside the
  frozen result and does not replace it. No frozen number changed.
- After maintainer review, the clock and disputed-credit match was corrected to
  the plan's "equal `nClicks` ≥ 3". The earlier scorer required four clicks.
  Only the sw119a/b match count changed (73 → 75); the offsets at printed
  precision, disputed credits, 584 = 27 + 557, every unit and the verdict are
  unchanged under the manual, `--auto` and `--gap 1` runs. The earlier rule is
  reproducible with `--min-clicks 4`.
- After automated review (post hoc correction), the mirror control now
  follows the plan's wording: A's first *labelled, undisputed* focal coda
  starting after b.end within 10 s. The earlier scorer took A's first focal
  coda of any kind and dropped the unit from the mirror when that coda was
  unlabelled or disputed. Under manual labels nothing changes (mirror 9/22,
  every unit, 27/27 and 0/15 identical). Under `--auto` one unit regains a
  mirror: sw091a>sw091b, caller row 2691, b row 2762 (*a*). A's first coda
  after b (row 2693, 0.26 s later) has no automatic label; the next, row 2695
  (*i*, 4.91 s), is used. Mirror agreement goes from 10/18 (.556) to 10/19
  (.526); the mirror odds ratio stays undefined. The earlier rule is kept as
  a sensitivity (`--mirror-first-any`), and a synthetic self-test
  (`--self-test`) covers an unlabelled and a disputed first coda. A separately
  written check (`vowel_match_check.py`) re-selects every mirror coda from the
  raw tables and agrees with the scorer on all 27 manual and 23 automatic
  units. The verdict is unchanged.

## Next decisive test

The test needs more simultaneous tag pairs with **both** wearers'
codas spectrally labelled. Candidates are the other 2014–2016 DSWP
deployments in S58B, or new CETI tag pairs. The labels should be
assigned by an annotator blind to the other tag. Rerun the frozen rule
unchanged and require ≥ 30 units on ≥ 3 dates. To separate a whale's
spectral state from tag placement, a whale needs to be labelled on two
different deployments, or the same coda needs a label from both tags.

Independent check: a separately written recount, not shared with the
scorer, rebuilt the offsets from the densest 3 s window of matched codas
and scanned a merged timeline. It reproduced 584 = 27 + 557, every exclusion
count, 27/27 and 15/15. This is the same analyst on the same data, a calculation check only.
