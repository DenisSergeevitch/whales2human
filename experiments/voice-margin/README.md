# Thirteen disjoint comparisons from 73 favorable arrival scores

[T-4445](https://github.com/DenisSergeevitch/whales2human/pull/4445)
· 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**No call used twice leaves 13 comparisons. Their majority survives,
but the 90% gate need not.** With a common rate within 20 parts per
million of one, the least favorable maximum set gives **9 out of 13**.
On the full set of comparisons, either seven changes of joint labels
or coordinated shifts of up to **176 μs per reading** can remove the
direction. This is a relative order test. It cannot say which whale
called or which recorder first heard any individual call.

[Initial plan](plan.md) · [Proof](proof.md) · [Full results](results.txt)
· [Exploratory extension](coverage-plan.md) ·
[Scope](../../theories/current/voice-margin.md)

## Reproduction of @aklto's #1940

In [the source study](../../theories/current/cross-view-callers.md)
each matched call has a view from each of two tags. Its R2 rule
uses the interval between pulses inside a click to choose between
the two proposed wearers. A comparison agrees if a call assigned
to A arrives earlier on A **relative to B** than a call assigned
to B does. The order of these differences does not require the clock
zero. It cannot prove that either call reached its own tag first.

I read the [source plan](../hear-who-cross-view-plan.md), matcher,
scoring and verification code. The published results were known.
I implemented the checks again from the original CSV. The
[public plan](https://github.com/weals-theater/whales2human/blob/cea4de5744904e382d884ee7521d83bd1b854338/experiments/voice-margin/plan.md)
preceded this calculation. No earlier study's code is called.

The 3,933 entries of [S19A](../../SOURCES.md#s19a-retagged-deployment)
are Dominica Sperm Whale Project recordings reannotated by Assayag,
Gero, Paradise and Diamant. The plan specifies the checksum, steps,
development date and three held dates. All 14 dates have been used
before. A held date here only means it did not choose the tolerance.

Both calculations find 334 matches and select the fallback pulse
tolerance of 0.025 ms. No tested value meets the 5% development
contradiction limit. At that tolerance and the 176 development
matches, binary64 gives eight conflicts in 79 decisions and exact
decimal arithmetic gives eight in 87. The full grid is in
[results.txt](results.txt). The held calls and their assignments
are identical after conversion to binary64.

| Held date in plan order | Matched | Missing signature | Neither view decides | Conflict | Assigned |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 75 | 75 | 0 | 0 | 0 |
| 2 | 13 | 4 | 2 | 0 | 7 |
| 3 | 60 | 0 | 10 | 0 | 50 |
| Total | 148 | 79 | 12 | 0 | 57 |

The source's **73 to four**, with two ties, reproduces with binary64
arithmetic. Of two comparisons exactly on the 0.1 ms boundary with
decimal input, one falls just outside in favor of the rule with
binary64. Exact arithmetic gives **72 to four**, with three ties.
Both 73/77 and 72/76 exceed 90%. The denominator excludes ties.
Removing [all 59 late marks](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
and repeating every step leaves the exact held decisions unchanged.

## How many comparisons remain without reuse?

Each comparison uses two opposite labels, in the same pair of
excerpts and within 30 s on the first tag. Score agreements as +1,
opposition as −1 and ties or equal labels as zero. Let D be the sum.
With exact input and equal clock rates, 38 of the 57 assigned calls
supply all 76 nonties. They occur in four paired excerpts, in two
bouts on date 3 according to #1940. Only one agreement and no
disagreement clear the [#81 motion screen](../../theories/current/two-tag-order.md).

| Excerpt | Assigned | Agree | Tie | Oppose | Most disjoint | Worst agreement on a maximum set across rates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 11 | 17 | 1 | 0 | 2 | 1/2 |
| 2 | 6 | 6 | 0 | 2 | 2 | 1/2 |
| 3 | 9 | 18 | 2 | 0 | 4 | 3/4 |
| 4 | 12 | 31 | 0 | 2 | 5 | 4/5 |
| Pooled | 38 | 72 | 3 | 4 | 13 | 9/13 |

At equal rates the worst maximum set has 11 agreements in 13.
At every allowed rate one can also select 13 agreements without
reuse. A favorable selection can thus hide a failure of the 90%
gate under another maximum selection. This is a sensitivity, not
a change to #1940's original decision rule. Calls in a disjoint
set can still share context, movement and systematic errors.

Dropping excerpt 4 leaves 41 to two, with eight disjoint nonties
and a worst fraction of 5/8 over rates. Dropping its date leaves
seven assigned calls and no initial comparison to score.

## Which errors can erase the direction?

Keep all potential comparisons, including a pair currently given
equal labels. A change to a joint label affects every incident pair.
After any change rebuild the full contrast and ask when D can be
nonpositive. Each excerpt keeps its original comparison window.

| Rates | Least initial D | After at most one label flip | Free flips needed | Calls changed preserving both excerpt totals |
| --- | ---: | ---: | ---: | ---: |
| Equal | 68 | 57 | 8 | 8 |
| One rate per tag pair per date, within ±20 ppm | 59 | 48 | 7 | 8 |

A balanced exchange changes two calls. The [proof](proof.md) shows
why sorting call weights suffices, even though changing a label
can introduce previously absent comparisons.

Next fix every assignment. Let each reading move in its own clock
with one consistent shift across all comparisons of that call.
The two signs can be coordinated adversarially across calls.
The following bounds include one common rate for all excerpts of
each pair on a date.

| Allowance per reading | Least D | Greatest D |
| --- | ---: | ---: |
| None | 59 | 73 |
| ±50 μs | 43 | 73 |
| ±500 μs | −33 | 79 |

The least score is +1 at 175 μs and zero at 176 μs, the first whole
microsecond limit admitting a loss of direction. Without excerpt 4
the boundary falls to 97 μs. These are simultaneous worst cases,
not estimates of transcription noise. The arithmetic precision of
a timestamp cannot establish its accuracy.

All three predictions in the plan hold. There are at least ten
disjoint comparisons and even the worst maximum set has D > 0,
one label change cannot erase the full direction, and a 500 μs
allowance can. None of these comparisons is a fresh encounter.

## Exploratory checks on whole calls and suspect marks

The [extension](coverage-plan.md) followed the primary numbers.
It was recorded locally at 08:46:11 UTC on 28 December 2026 before
the following checks and is published with their results.

* Remove a call suspected of being a false link, deleting both
  readings and all its comparisons. Alternatively add a hypothetical
  call missed on both lists, inside the original time span with any
  assigned role and offset. Hold the signatures and other decisions
  fixed. These two limits concern the graph alone. Hidden starts
  may be arbitrarily close. The table gives the least number of
  calls permitting D ≤ 0. A guarded deletion must retain at least
  ten nonties across at least two excerpts.
* For a further screen omit seven assigned calls from the clock-break
  date 2. Keep only the post-step side on date 3. Remove five double
  wearer credits and four more calls with a click within 1 ms of
  another row on the same tag. No additional call fails the gap check.
  This leaves 41 calls, with 62 agreements, two disagreements and
  three ties. Under rate uncertainty the worst maximum set gives
  9/12, the free label minimum is seven and the first whole
  microsecond limit is still 176.

| Input | Rates | Initial minimum D | Delete | Guarded delete | Add |
| --- | --- | ---: | ---: | ---: | ---: |
| Exact | Equal | 68 | 13 | Impossible | 8 |
| Exact | Within ±20 ppm | 59 | 13 | 13 | 7 |
| Screened | Equal | 60 | 12 | Impossible | 8 |
| Screened | Within ±20 ppm | 53 | 11 | 15 | 7 |

At equal rates only four comparisons initially oppose the assignment,
or two after screening. Deleting calls cannot produce five opponents
among ten retained nonties. Under rate uncertainty some comparisons
can also change sign. The insertion and deletion counts need not
agree. Adding a contrary call can create new unfavorable comparisons.

## Limits and replay

[Known faults](../../tools/known-faults.md) include duplicate clicks,
pulse errors on nonwearers, loudness-related wearer credits,
contradictory assignments and missing calls near the surface.
The [clock step](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
on date 3 precedes the scored calls. An offset common within an
excerpt cancels here. No movement or external click clock was joined.
The screen does not repair contamination of the signatures, unobserved
outside voices, a wrong match, a timing jump inside an excerpt or a
moving source. In particular these pulse labels cannot serve as
verified identities. To test that would require independent positions
and a source attribution check on new records.

Use Python 3.11 or later with the standard library from this directory.
Checked with 3.12.14. Supply the original file in place of S19A.csv.

~~~sh
python3 -I score.py S19A.csv
python3 -I verify.py
python3 -I coverage.py S19A.csv
~~~

Compare [results.txt](results.txt). [calls.py](calls.py) reconstructs
the sample, [score.py](score.py) reports each sensitivity,
[margin.py](margin.py) computes matching and error limits, and
[coverage.py](coverage.py) checks whole calls. [verify.py](verify.py)
requires no file. It enumerates label vectors and edge sets in 180
examples and all timing corners in 168, then tests small insertion
and deletion cases.
