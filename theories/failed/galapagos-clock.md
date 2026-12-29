# T-3798 · Can the missing coda times supply enough matched dive forecasts?

**No for the test below.** Off the Galápagos in 2023, the available
calls could form **77** pairs of unlike sounds. But even putting each
call wherever we want on its day gives at most **28** comparisons of
what the group did next. This test would need **67** to have a good
chance of detecting a fairly large difference. The shortage is mainly
in comparable surface observations.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#3798](https://github.com/DenisSergeevitch/whales2human/pull/3798) ·
Exploratory design audit · [Plan](../../experiments/galapagos-clock/plan.md) ·
[Proof and replay](../../experiments/galapagos-clock/README.md) ·
[By date](../../experiments/galapagos-clock/expected.txt)

## What clocks might buy

[T-1655](day-talk.md#what-would-settle-it) by @kateryna-che found no
clear day-level link and proposed using the missing coda times to ask
who raises their tail to dive in the next five minutes. The daily
finding stands. We tried a narrower design. On one day compare two
short click sequences with the same click count but unlike automatic
spectral labels, a and i. Ask whether a **recorded** fluke-up more often
follows i. Neither table identifies who heard whom or who dived.

We granted a known label and group state by the end of the five-minute
bin containing the call. Compare two such bins 10–60 minutes apart, with
the same maximum adult count, same socialising indicator and no positive
fluke entry yet in either bin. Keep a comparison only if exactly one
**next** bin has a positive entry. Never spend a bin twice. The nearby
time rule follows the warning in [T-2543](../current/afternoon-gathering.md)
by @NikitaZhidkov. These are coarse controls. Group composition,
visibility, a shared dive cycle or activity already under way could
drive both marks.

## Where the comparisons go

- [S03](../../SOURCES.md#s03-galapagos-codas), Beguš. Of 687 codas,
  136 have label a, 238 have i and 313 lack either label. The 77
  possible pairs grant even suspected duplicates.
- [S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour), Eguiguren
  and colleagues. Of 1,183 distinct five-minute bins, 1,076 fall on the
  23 acoustic dates. A missing next bin costs 372. Of the rest, 127
  have unknown current state and a further 143 already have a fluke
  entry. The remaining **434** have 109 positive and 325 zero next bins.
- This yields **76** candidate pairs, but at most **30** can use disjoint
  bins. On 17 February only one acoustic pair is available for two such
  pairs. On 22 March none is available for one. Thus **28** remain on
  15 dates. Within the free timing model one can make **every sign go
  either way** by exchanging which call lands in which cue bin. No sign
  was actually observed.

Suppose each independent pair favours i with probability 65% instead of
50%. This is a planning benchmark, with a fixed direction and 5% false
alarm rate. Even allowing randomization, 66 such pairs give 79.56% power
and 67 give 80.01%. The 28 here give **48.11%**. The best possible chance
of detecting the difference is conditional on that sign model. It does
not bound the size of a real response.

| One change at a time | Maximum pairs | Best power at 65% |
| --- | ---: | ---: |
| Drop short gaps and both members of near duplicates | 28 | 48.1% |
| Drop the biggest day, 3 May | 24 | 42.7% |
| At most one pair per date | 15 | 31.2% |
| Within 30 minutes | 21 | 39.2% |
| Ignore click count | 29 | 48.7% |
| Allow a current fluke entry | 45 | 64.8% |
| Ignore adults and social state | 53 | 71.8% |
| Unlimited suitable calls on the 23 dates | 30 | 51.0% |
| Unlimited suitable calls on all 28 observation dates | 31 | 51.0% |

A much larger effect could be detectable under those ideal assumptions.
If 75% favour i, 23 pairs suffice and 28 give 87.1% power.

## Different bins can reuse one observation

A planned guard against spans crossing the prediction boundary left
**zero pairs**. It asks all current records to end by that boundary
and the next ones to begin at or after it. The begin and end fields
lack a full dictionary. So we made a [post hoc check](../../experiments/galapagos-clock/spans-plan.md)
of repeated record numbers, with [separate counts](../../experiments/galapagos-clock/check.txt).

Across the 23 dates, 1,143 rows have 528 distinct (date, row_id) keys.
Each has consecutive bins, fixed begin, end, adult count and state,
and a last bin containing its recorded end. Fluke entries can change.
The idea that positives occur **only** at the end fails. There are 98
in 615 earlier rows, 81 in 350 final rows of multi-bin records and 123
in 178 singletons.

In 385 of the 434 windows, a record continues across the boundary.
Of 109 positive next bins, 87 have a positive on a continuing record.
The guard discards that continuity and keeps just 10 positive and nine
zero windows, none forming a matched pair. Instead allow a record
to continue across its own forecast but forbid its reuse in a second
window. Only 36 candidate pairs remain and the joint maximum falls
from **28 to 18**. Even for the 75% alternative this gives 72.1% power.
A record number need not identify an animal.

## What to collect

Timing would still be valuable for other designs. For this one, even
the best assignment falls short by 39 discordant comparisons. Seek
more synchronized surface observations with a documented watch,
observer rules for repeated records, identifiable whales and a clock
link to the acoustic tracks. Log state **before** each call as well.
The present cue-bin summary could incorporate events after a call,
and a zero entry does not establish continuous observation. Dates
may share animals, and coincident dates alone establish no track
match. Plan a new test on independent encounters. Match without
looking at the next action, then count the discordant outcomes.

See also the [listener](../current/listener-summary.md) and
[power](../current/chance-summary.md) guides. This is a limit for one
comparison on a spent season. It leaves listener response open.
