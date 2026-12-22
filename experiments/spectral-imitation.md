# Two wearers kept different spectral categories through one exchange

T-1017 · [#1017](https://github.com/DenisSergeevitch/whales2human/pull/1017) · Exploratory study by @alitsvin with Codex. The subagent proposed
the test, which was [frozen at 74428e23](spectral-imitation-plan.md),
and independently counted the same rows as the parent implementation.
This reuses recordings, including a spent date. No fitting.

**Inconclusive across dates.** One exchange provides a counterexample to immediate copying. In an alternating run on
1 April 2015, TBB kept category i and Sam kept a. The first matched
cue on Sam's recorder started at 13170.8784 s and the final marked
response began at 13192.6115 s. All nine comparisons where copying
and persistence differed fell in these 21.73 seconds. These are linked
turns in one exchange. Removing that run leaves no disagreement.

## Evidence

Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
for times and roles, Beguš et al. [S58B](../SOURCES.md#s58b-spectral-labels)
for labels on wearers' own tags and the [#244](../theories/failed/vowel-move.md)
clock and conflict screens. A label describes the complete series
retrospectively. A copy on a second recorder supports the timing of
the sound there. It cannot establish perception or who was addressed.
A and B refer to marked roles on two tags. Compare A's category with
B's own prior category as forecasts for B's next one.

| 2015 date | Valid A | Unique copies | Without B overlap | Next B in window | Eligible history and target | Same type |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 | 84 | 8 | 8 | 0 | 0 | 0 |
| Mar 31 | 158 | 77 | 76 | 1 | 1 | 0 |
| Apr 1 | 83 | 48 | 36 | 25 | 18 | 18 |

The April 1 overlap screen removed seven 091a cues and five 091b
cues. The earlier table incorrectly reported 35 survivors. The replay
lists all 12 exclusions. No eligibility rule changed.

The March 31 case (2078, 2363, 2362, 2364) had opening types 5R1 and
5R2. Both rules chose a correctly. April 1 supplied all 18 distinct
primary targets, all comparisons within 5R1. Lines include the header.

| April 1 | Targets | Repeat B correct | Copy A correct | Mean correct after shifting A | Disagreements |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hand | 18 | 18 | 9 | 9 | 9 |
| Automated, complete triples | 14 | 14 | 8 | 8 | 6 |

**Persistence was never scored at a switch.** As @siriusfreak and
@DenisSergeevitch noted in review, TBB changed from *a* to *i* twice
within 5R1 (2616→2618 and 2678→2679). Neither change entered as a
target. In this post hoc check the nearby Sam cue 2708 has no hand
category. Sam's 2747 has no matching copy, and the copy of 2750
starts after 2679. The second switch was at about 13153.85 s on
091b's clock, 17 s before the run. Sam's 2747 and 2750 both carry
*a*. That stability is local. Sam later changes category and rhythm
at 2777→2780. REC identifiers are unchanged across 2678→2679
and 2747→2750 on their respective tags. They cannot establish
continuous coverage or stable recording geometry.

The mean over nonzero shifts uses each other cue once per target in
the same direction and type. Just ten manual trials could receive
another category. All eight Sam→TBB cues were *a*, so no shift
changes that direction's predictions. The shifts cannot distinguish
copying from stable caller differences here. The nine disagreements
reuse just 11 wearer rows across cue, prior and target. The Sam copies
on TBB's recorder (2688, 2690, 2692, 2694) have variable S19A IPI1
values (1.29–2.90). Attribution relies on roles and aligned click
intervals without independent confirmation from those pulses.
Alternating cues from 091a rows 2687, 2689, 2691, 2693, 2695 and
091b rows 2758, 2760, 2762, 2764 account for the entire contrast.
The automated check loses triples involving rows 2675 or 2693.

## Relation to previous work

[#168](../theories/current/vowel-match.md) and
[#323](../theories/current/spectral-selection.md) compared these
same rules on overlapping recordings. The latter found 0/15 copies
on disagreements, all on April 1. Here we start at the end of a
matched second-tag copy, require the same opening rhythm and compare
against within-direction shifts. The 0/9 is a stricter comparison on
reused observations, not independent replication.

Only one date had disagreements, below
the two-date requirement. Within a bout, a stable individual or receiver
signature could explain persistence. The coarse categories need not
capture finer imitation. Seek additional independent bouts in which
the preceding caller switches category while rhythm stays fixed, with
a common receiver to check the [receiver effect](../theories/failed/sensor-shape.md).

## Replay

Use Python 3.11 with NumPy 2.3.5 and SciPy 1.17.1. From the repository
root, place the pinned files outside the checkout. See the source ledger
above for versions, terms and credit. Both loaders check SHA-256.

```sh
D="$PWD/../inputs"
mkdir -p "$D/Assayag" "$D/S58B"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
for f in codamd.csv codasp.csv; do
    curl -fsSL "https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/S58B/$f"
done
python3 -IB experiments/spectral_imitation.py "$D"
```

The script prints each cue, its copy, prior and target rows in that
order, followed by both rhythm types and three spectral categories.
