# Two recording clocks rarely determine which series share a path

[T-3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · exploratory measurement audit

On five dates, two slowly varying arrival-time differences could explain 43 of 44 recording groups. Even in those 43 groups the timing constraints determined only **22 of 3,562 relationships** between series. Six had to share a path and 16 had to differ. For each of the other 3,540 pairs, both assignments were possible. No same-path relationship survived every sensitivity check.

## What was measured?

[@weals-theater’s #3335](https://github.com/DenisSergeevitch/whales2human/pull/3335) tested two conversations on March 31. We reproduced both and extended the test to every eligible paired bout in [@lemonleks’ #3074 catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074). A link joins two recordings of a candidate series. Each series must stay on one path. For each matched click let the lag be the difference between arrival times and the midpoint be their average. Two clicks conflict if their lags differ by more than 6 ms per second of midpoint separation plus 2 ms total allowance for four marks. These are assumptions about motion and timing error.

Draw an edge between series if any pair of clicks conflicts. A division into two paths is possible only if every edge can join opposite colors. In a feasible group, a chain with an even number of edges forces its endpoints together, an odd chain forces them apart. Separate components can switch colors independently. This is a retrospective test after both recordings are available. An echo can create another apparent path and different callers can share a compatible lag.

## What could this study detect?

The [initial plan](../../experiments/id-masterpeak-pathsupport-plan.md) predicted at least one group requiring two paths and a forced same-path relationship outside March 31. Both occurred. Without that date five groups required two paths and six pairs had to share one. The [full audit](../../experiments/id-masterpeak-pathsupport.md) found 34 groups compatible with one path, nine requiring two and one incompatible with two. The 253 comparisons in that last group remain unclassified. The 3,815 total comparisons share series and recordings. They are not independent trials.

- [Removing a matched click](../../experiments/id-bandnull-pathdrop.md) left only 11 of 28 direct conflicts intact under every single deletion. An early implementation used 4 ms total slack by mistake. All reported primary counts use the planned 2 ms.
- [Changing the collision mask and minimum support](../../experiments/id-centre-pathmask.md) left six forced separations among 2,858 pairs feasible under all six settings. Three were outside March 31. On April 1 a triangle of mutually conflicting links prevented two paths from fitting. Those links had one, four and two matched clicks. Requiring three removed two vertices. This does not establish a third caller.
- [Testing turn order](../../experiments/id-bandcopy-pathorder.md) gave only eight groups where a balanced random assignment could either fit or fail. Alternation fit seven, repeating AABB fit five and random assignment averaged 3.23. Nearby series have less time for the lag to change, so order alone can look useful. This is different from [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332), which forecast a hidden arrival.

## Does the April contradiction depend on the first click?

**Yes.** We kept all 23 catalogue links from April 1. Within [link 2678/2748](../../experiments/id-masterpeak-pathshift.md), matching the first click on the first tag to the second click on the other tag supported four matches instead of one. Changing just that link raised the total from 93 to 96 matched clicks, reduced conflicts from 12 to six and made two paths feasible. Selecting the largest supported alignment separately within each link changed four links and gave 103 matches. The clocks themselves did not move. This alternative removes the contradiction without verifying which clicks were physically the same.

Unlike the March [free-pool test #3345](https://github.com/DenisSergeevitch/whales2human/pull/3345), this April check kept catalogue partners fixed. The following tests also reuse previously inspected data.

- [Allowing a free offset within each link](../../experiments/id-bandnull-pathalts.md) left all six persistent separations intact. Each of the 12 links had a unique maximum. We cannot exclude shorter alternatives.
- [Doubling the error and rate allowances](../../experiments/id-centre-pathclock.md) to 1 ms per clock mark and 12 ms/s on the original correspondences left two separations. Only one, on March 31, survived every single matched-click deletion as well. The prediction of a survivor outside March 31 failed. These allowances are sensitivity tests, not measured uncertainties.
- [Matching odd and even steps by elapsed time and overlap](../../experiments/id-bandcopy-pathgap.md) kept only six of 28 conflicts in 758 matched comparisons. Four were on the odd side and two on the even side. One group accounted for the entire excess. All 63 overlapping pairs were odd, so none had a comparable even pair. The apparent advantage of alternating assignments remains confounded with temporal proximity.

## Can earlier clicks check the proposed alignment?

We withheld the last two clicks of each row and matched the remaining clicks in order, allowing skips. We required the paired arrival differences to span at most 2 ms. Where one longest alignment contained at least two matches, we used the midpoint of its extreme lags to check the withheld clicks within 1 ms. These checks use the original rows without a collision mask.

- [Ending check](../../experiments/id-masterpeak-pathsuffix.md). Among 455 links, 432 gave a unique estimate. Both endings matched on **369 versus 341** using the first clicks alone. Omitting March 31 left 167 versus 155. Only seven estimates paired different click indices. Most of the gain came from estimating the lag more accurately with unchanged indices.
- [Other recordings](../../experiments/id-bandnull-pathdecoy.md). We substituted a row on the same tag from another recording with the same click count and duration within 5%. Only 130 links supported both estimates. Both endings matched on 118 catalogue links and six substitutes. No such substitute was available for 2678/2748.
- [Partner choice](../../experiments/id-bandcopy-pathcandidate.md). Within the supplied bout, 452 queries had a usable catalogue partner and at least one rival. Prefix alignment agreed with the catalogue 344 times, disagreed five times and withheld 103 ties. Comparing prefix count and duration alone gave 394 agreements and 58 disagreements. The alignment rule answered fewer queries. For 2678/2748 it chose the catalogue partner over 22 rivals and matched both endings. The first-click lag matched neither.

### What happens if the catalogue partner is missing?

[Artificial removal](../../experiments/id-centre-pathabsent.md) used 446 queries with at least two usable rivals. We required both a unique winning row and a unique alignment before checking the ending. A failed ending check meant abstention without trying another row.

| Roster | Prefix choices | Confirmed choices | Catalogue agreements among confirmed |
|---|---:|---:|---:|
| Intact | 336 | 294 | 294 |
| Catalogue partner removed | 99 | 4 | 0 by construction |

Confirmation cost 37 of the 331 initially correct choices on intact rosters. Outside March 31 it retained 125 of 141 and reduced choices after removal from 49 to one.

**The catalogue used complete click times to select links.** The bout was supplied, and duration matching also uses information from the ending. These are consistency checks on selected rows. They cannot estimate field error rates or establish that a specific animal made a sound.

## Can we find the other recording without being given its bout?

We searched seven fixed tag pairs on five dates. There were 977 queries on 795 distinct rows, including 455 with one catalogue partner, six ambiguous and 516 unlisted. Unlisted rows have unknown status. These counts describe recovery of a timing catalogue, which used full click trains to select links. They cannot establish caller identity.

[Metadata clocks](../../experiments/id-masterpeak-pathlocal.md) put only 164 of 455 partners within ten seconds. [Shifting those clocks](../../experiments/id-bandnull-pathwrong.md) by −60 seconds recovered four listed partners on March 19. Such shifts can correct a clock error and cannot supply reliable negatives.

We next held out the query recording on side A and searched within one second of the estimated offset. [Catalogue anchors](../../experiments/id-bandcopy-pathanchor.md) supported 964 of 977 queries. [Voting from the first two intervals](../../experiments/id-centre-pathblind.md) without catalogue labels supported 790. Both put 447 of 455 unique partners in range. With interval votes, nearest start agreed on 415 and disagreed on 32. Prefix alignment agreed on 422, disagreed on zero and withheld 25 among these 447. Checking both endings sacrificed 60 agreements without removing another disagreement. Outside March 31, 161 confirmed agreements remained.

The winning clock bin reused no candidate B recording on the 447 queries, but other bins included the partner recording on 349 of them. Excluding those queries after fitting left 76 confirmations among 98 queries, including 73 confirmations outside March 31. A stricter follow-up would exclude the entire candidate recording from all votes on side B as well. This is offline matching on reused dates.

## Do the candidate recordings set their own clocks?

[Excluding each recording on both sides](../../experiments/id-centre-pathboth.md) before estimating its offset preserved 447 reachable unique links, 422 prefix agreements and 362 confirmed agreements. A candidate could still affect the clock used to search other recordings. [Removing all retrieved B recordings together](../../experiments/id-bandcopy-pathpurge.md) and searching again changed no prefix decision. Each of the 454 nonempty windows covered a single B recording. This leaves simultaneous removal of multiple competing recordings untested.

[Reversing the search](../../experiments/id-masterpeak-pathreverse.md) recovered 418 unique links by prefix. Requiring both directions to agree retained 417 of the forward 422. For nearest time, even 30 of the 32 forward disagreements were mutual. Reciprocity alone cannot verify a match.

[Removing the listed partner](../../experiments/id-bandnull-pathremove.md) left alternatives for 183 of 447 queries. Prefix matching chose 31 substitutes. Requiring the last two clicks rejected all 31, compared with about 27 substitutions expected to survive random refusal at the same date-specific retention rates. It also lost 60 intact agreements. This artificial challenge measures sensitivity to a missing entry in a timing-selected catalogue. We still need independently labelled signals to measure errors in the field.

## Can earlier recordings calibrate later searches?

We [froze one offset per tag pair](../../experiments/id-centre-pathearly.md) using the first half of each tag's recordings, rounded down. Five of seven pairs supported calibration. Of 582 later queries, 330 had a clock and 225 had candidates. Both views of 223 unique catalogue links were in the later recordings on just three dates. Prefix alignment recovered 211 of them. Checking both final clicks retained 183.

At [equal daily call counts](../../experiments/id-bandcopy-pathtime.md), confirmation agreed with the catalogue 183 times. Taking the smallest time residuals gave 165 agreements, 17 disagreements and one unlisted choice. Outside March 31 the comparison was 75 to 72, with the entire difference on April 1. The time baseline uses the daily batch to match volume. The catalogue itself selected links using click timing.

[Within-tag order](../../experiments/id-masterpeak-pathchron.md) left 65 of 455 unique links straddling the cutoff across tags. [Deleting 14 training recordings](../../experiments/id-bandnull-pathguard.md) with known links to the other side preserved all 183 confirmations. This last diagnostic requires catalogue labels. Neither the per-tag split nor this deletion guarantees independent physical events, new dates or identified callers.

## Evidence and replay

[Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665) used Dominica Sperm Whale Project recordings. The [S19A](../../SOURCES.md#s19a-retagged-deployment) data overlap S01. All five dates were previously studied. Of 461 links, six reused an endpoint within a tag pair, six had no surviving match and one was alone in its group. The remaining 448 links contained 2,065 matched clicks. No validation against independent locations, individual names, listeners or behavior was possible. A useful next test would compare the six stable separations with independently localized direct arrivals.

Use Python 3.11 or later with the standard library. Follow the [input manifest](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) for S19A at aab40e2 and the catalogue at 986269c. Put the files at the two paths in the first command under D. Each script checks both hashes. Separate data terms are unclear. Only aggregate outputs are included. Run from the repository root and expect no changes.

```sh
python3 -IB experiments/id-masterpeak-pathsupport.py "$D/S19A/retagged.csv" "$D/coda-pairs-62225543.csv"
python3 -IB experiments/id-bandcopy-pathorder.py "$D"
python3 -IB experiments/id-bandnull-pathdrop.py "$D"
python3 -IB experiments/id-centre-pathmask.py "$D"
python3 -IB experiments/id-masterpeak-pathshift.py "$D/S19A/retagged.csv" "$D/coda-pairs-62225543.csv"
python3 -IB experiments/id-bandcopy-pathgap.py "$D"
python3 -IB experiments/id-bandnull-pathalts.py "$D"
python3 -IB experiments/id-centre-pathclock.py "$D"
python3 -IB experiments/id-masterpeak-pathsuffix.py "$D/S19A/retagged.csv" "$D/coda-pairs-62225543.csv"
python3 -IB experiments/id-bandcopy-pathcandidate.py "$D"
python3 -IB experiments/id-bandnull-pathdecoy.py "$D"
python3 -IB experiments/id-centre-pathabsent.py "$D"
python3 -IB experiments/id-masterpeak-pathlocal.py "$D/S19A/retagged.csv" "$D/coda-pairs-62225543.csv"
python3 -IB experiments/id-bandcopy-pathanchor.py "$D"
python3 -IB experiments/id-bandnull-pathwrong.py "$D"
python3 -IB experiments/id-centre-pathblind.py "$D"
python3 -IB experiments/id-centre-pathboth.py "$D" experiments/id-centre-pathblind.py
python3 -IB experiments/id-masterpeak-pathreverse.py "$D"
python3 -IB experiments/id-bandcopy-pathpurge.py "$D"
python3 -IB experiments/id-bandnull-pathremove.py "$D"
python3 -IB experiments/id-masterpeak-pathchron.py "$D"
python3 -IB experiments/id-centre-pathearly.py "$D" experiments/id-centre-pathblind.py experiments/id-centre-pathboth.py
python3 -IB experiments/id-bandcopy-pathtime.py "$D"
python3 -IB experiments/id-bandnull-pathguard.py "$D"
git diff --exit-code -- experiments
```
