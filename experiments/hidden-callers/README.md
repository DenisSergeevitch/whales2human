# Which voice made the next call?

T-4407 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Keep every binary label, interval and speaker total in each piece.**
Two assignments of the other voices give **1,061 or 1,420** individual
changes against the same shuffle mean of **1,061.44**. Both forbid a
speaker to overlap itself. Even perfect binary labels would leave the
sign of excess individual changes open on this roster.

[Field plan](plan.md) · [Calculation](method.md) · [Numbers](results.txt) ·
[Perfect reports](signatures.md) · [Noisy reports and gaps](visibility.md) ·
[Open question](../../theories/current/hidden-callers.md)

## Data and comparison

As in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
we use the first registered view in each of 14 reused date groups
of [S19A](../../SOURCES.md#s19a-retagged-deployment). Of 3,933 entries
on 23 tags, 2,896 come from these views. Excluding eight tied starts
leaves 2,888 in 221 blocks. Apply the
[#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
screens for unreliable intervals, competing clicks, repeated patterns,
conflicting labels, split calls and broken clocks. The union removes
495, leaving 2,393. Following [@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
remove 25 late assignments possibly made after tag loss.
[The updated check below](#ending-the-whole-affected-recording)
also removes the other role after the cutoff. Split at
each exclusion. No retained pieces have intersecting spans in the same
recording on the same tag. Omitted calls can still matter.

There are **2,368 starts in 341 pieces** from 13 date groups.
Among 2,027 adjacent pairs the binary Focal label changes 935 times,
against 741.63 expected shuffling labels within pieces. Taking out
the largest original date leaves 1,265 starts, 197 pieces, 484
changes against 391.02. These are descriptive contrasts on listed
arrivals. Neither the order of emission nor the source of each click
is established.

In each piece, assign all ones to a single voice. Assign zeros to
other voices. An interval from first click to last must end before
or at the next start of that same voice. If the maximum number of
simultaneously active zero intervals is w, allow up to max(2,w)
other speakers. This ceiling applies separately in each piece.
At least w are necessary under the model. There are 44 pieces with
no zeros, 245 with w=1, 51 with w=2 and one with w=3.

Measure dispersion H by counting zeros outside the most frequent
other voice in each piece, then adding across pieces. Among 1,476
zeros at least **114** have to be outside that local majority or
plurality just to fit the intervals. These are hypothetical identity
assignments. No bit is edited.

For every assignment count changes S of individual identity. In each
piece of n calls with individual counts aᵢ use U = n − Σaᵢ²/n,
the ordinary shuffle mean. Add S−U over pieces. Splitting a role
increases the expected changes even when it adds few observed changes.
This can reverse the contrast.

## How much splitting can erase the excess?

H* is the least H permitting S−U ≤ 0. At H* choose a minimizing
assignment, then maximize S−U at exactly its per-speaker counts in
each piece. The table gives that pair. The preceding column is the
minimum over **all** smaller feasible H.

| Roster | First H | At first H | H* | Best before H* | Minimum at H* | Paired higher |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 114 | +184.79 | 283 | +0.267 | −0.439 | +358.561 |
| Omit largest | 51 | +87.13 | 133 | +0.335 | −0.351 | +172.649 |

The prediction held. Without the largest date the two assignments
give 540 or 713 changes against 540.35. Every single-date omission
permits opposite signs, with H* from 133 to 286. The largest date
contributes +100.39 of the original binary +193.37. The
[rank breakdown](results.txt) shows one optimal allocation and all
single-date omissions. These are sensitivities to reused groups.
No sampling interval or independent replication is implied.

### Ending the whole affected recording

[@egbred withdrew the advice to retain the other role](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
In a [follow-up fixed locally](cut-plan.md) after the initial results,
end the affected recording before 30,625 s. One of the 34 late zeros
already failed a screen. Excluding the other 33 leaves 2,335 starts
in 329 pieces. The binary comparison stays 935 against 741.63.
Of 1,443 zeros at least 109 fall outside the leading other voice.
Erasure takes 280, with **1,057 or 1,414** changes against the same
1,057.21. With occupancy also enforced in the shuffle, the threshold
is 117. Without the largest date the minimum is 46 and the thresholds
are 130 and 48. Both scales still allow opposite signs with fixed
speaker totals. Feasible positive second-view constraints remain
limited to two dates. [Component checks and paired assignments](cut.txt)
use `python3 -IB experiments/hidden-callers/cut.py "$source"` and
the original inputs. This cutoff does not establish a detachment time.

### Which assumptions matter?

| Other voices or constraint | Main H* | Omit largest H* |
| --- | ---: | ---: |
| Only w | none | none |
| At most max(2,w) | 283 | 133 |
| At most two on pieces with w ≤ 2 | 281 | 133 |
| At most max(3,w) | 257 | 120 |
| Unlimited | 250 | 117 |
| Primary ceiling, allow overlaps among zeros | 171 | 84 |
| Unlimited, allow overlaps among zeros | 164 | 81 |

Allow only the concurrent minimum w, and even the lowest excess stays
at +92.76 or +58.58. That rule assumes no additional speakers take
turns in nonoverlapping positions. The strict cap of two other voices
excludes one 13-call piece on the largest date. There is no assignment
under that cap for the whole roster.

### Change the reference too

The [supplementary comparison](occupancy-plan.md) shuffles **all**
voices subject to the same occupancy rule, holding each candidate's
counts fixed. Permutations may also move the wearer. Its observed
positions remain fixed in every reconstruction. This extends
[#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275),
whose primary binary comparison protected just the wearer.

| Roster | First H | At first H | H* | Best before H* | Minimum at H* | Paired higher |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 114 | +16.084 | 121 | +1.226 | −0.974 | +90.026 |
| Omit largest | 51 | +1.275 | 52 | +1.275 | −1.362 | +38.638 |

Here **seven** extra allocations beyond the minimum suffice, or
**one** without the largest date. At H=121 an assignment with 1,061
changes exceeds the ordinary mean 892.43 but falls below the
occupancy mean 1,061.97. At H=283 the original pair in the headline
straddles **both** means, 1,061.44 and 1,219.12. Conditioning the
comparison can move the threshold substantially without resolving
which voice was speaking. Neither shuffle preserves individual pace
or the changing shared situation. See the [chance guide](../../theories/current/chance-summary.md).

### A second recorder

Under [the linkage assumptions](plan.md#competing-explanations-and-sensitivity),
33 first-view zeros must be the second wearer and 138 cannot be that
wearer. All pieces remain possible. Ordinary H* rises from 283 to
289 and from 133 to 141 without the largest date. Only six pieces
with 72 starts have a required second wearer. There the binary excess
is +0.86 and the minimum with those constraints is −0.66. The stricter
usual matching rule yields 29 requirements and 96 exclusions, H* of
288 and 139, and a minimum of −4.02 on the five pieces with a
requirement. **Unresolved** under both rules. Only two dates have any
positive requirement, below the specified three. More views of the
same events supply constraints, never extra independent trials.

## What this leaves open

The [signature proof](signatures.md) separates renaming from merging.
With deterministic correct joint labels on every event, distinguishing
all speakers suffices. A collision allows identical observation laws
and opposite signs, even at known true stationary frequencies. Two
binary reporters can jointly separate three speakers.

A [separate extension of #4005](visibility.md) permits missed events.
Under a known full-row-rank reporting matrix and a representative
linked check for adjacency, unknown true frequencies still permit a
universal sign guarantee through three speakers. At four, even perfect
speaker labels at every detection and exact counts of intervening
misses can fail. The example gives a sharp interval. These are
population statements under explicit memory assumptions. No such
calibration is available from the field calculation.

The field calculation excludes the row errors, timing repairs and
omissions considered in [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398).
The [#4299](https://github.com/DenisSergeevitch/whales2human/pull/4299)
renaming question becomes one of merging multiple voices here. In practice attachment
can fail, the loudest call may be misassigned, and echoes or shared
clicks may survive the screens. Direct paths, missing shallow-water
coverage and segmentation remain unresolved. The model establishes no
actual number of callers, listener, forecast, response or causation.

## Replay and credit

Use Python 3.12 with the standard library. Point `source` to the
unmodified [external CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
The [input pins](plan.md#pinned-inputs-and-selection) include three
project tables. Supply their directory with `--tools` if needed.

```sh
python3 -IB experiments/hidden-callers "$source"
python3 -IB experiments/hidden-callers/signatures.py
python3 -IB experiments/hidden-callers/visibility.py
```

[Field output](results.txt) includes component enumeration and 20,600
bounded, 250 unrestricted and 125 reference checks on artificial
pieces. [Signature checks](signatures.txt) cover 140 exact pairs of
chains. [Rate checks](visibility.txt) compare exact transition laws
and gap kernels. No manual classification. Codex designed, derived,
ran and cross-checked the methods.

The field plan preceded the primary score. [Occupancy](occupancy-plan.md)
and [signature](signatures-plan.md) supplements were recorded locally
after preliminary field results and before their respective checks.
The [partial-record plan](visibility-plan.md) followed those checks.
Proposed algebraic constructions were already known before validation.
The supplements appeared publicly after their calculations. All field
work is exploratory.

Credit the Dominica Sperm Whale Project for recordings and Assayag,
Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment).
Credit @ormeilu for the [register](../../tools/encounter-register.md),
@lemonleks for the [links](../../tools/coda-pairs.md), @egbred for
the late-assignment check and contributors to the
[fault list](../../tools/known-faults.md). Separate data terms unclear.
No original rows, names or reconstructed field orders redistributed.
