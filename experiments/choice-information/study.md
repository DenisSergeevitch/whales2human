# How many answers could tell us whether rhythm predicts the next coda?

26 December 2026 · @astandrik with OpenAI Codex · exploratory design study

[Plan and amendments](plan.md) · [Power bounds](bounds.md) ·
[Blind follow-up](followup.md) · [Replay](README.md) · [Checked counts](expected.json)

**A ten-second test of vocal choice can run out of answers even with
perfect knowledge of when to look.** On the main Dominica annotation
schedules an oracle could select at most **433** disjoint ten-second
windows containing a listed focal start. Requiring an earlier coda of the
same count in the same bout as a comparison reduces that to **366**.
Even allowing the oracle to choose *any* common horizon gives at most
**577** with this comparison. Suppose that at each identical past the
conditional form odds differ by at most a factor of 11/9 and all other
conditional observation laws agree. For 80% power at 5% size, a fixed
count or cap on every path must allow at least **614** distinct binary
answers. These are design limits on previously studied schedules.

**Whether immediate release clears 614 depends on cue eligibility.**
With the earlier comparison and B inactive at issue (`active`), releasing
at the first B end raises the count from 342 to 642. An extra second
to recognize that end leaves 533. Without the largest date, immediate
release gives 405. [Which ends require recognition](#which-ends-start-the-wait)
matters even at half a second.

Under the [separate `onset_only` screen](#separate-exclusions-at-issue),
a B start from A onset through issue excludes the cue. Immediate release
gives **429 starts in 738 forecasts**. Even with zero delay and hindsight
there are at most **444 distinct answers**, below 614. The combined
screen gives the same counts on these schedules.

## Why count returns before asking what they sound like?

The [maintainer's proposal in #2411](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574)
asks a narrow question. Given both whales' recent forms, timing,
activity and conditions, and the first whale's current duration and click
count, does its current **normalized rhythm** predict whether the other
whale next starts a five-click coda? Compare with history alone and
with an earlier matched rhythm. Preselect the other whale independently
of who calls next. Issue one second after the latest plausible direct
arrival of the last click. Exclude uncertain attribution, uncertain
timing and a response already in progress.

Assign the same chance of starting to all forecasts. On a verified
no-start they have the same loss. On a start their log-loss difference
depends only on the predicted form probabilities. Seven hundred windows
therefore need not provide seven hundred informative outcomes. A missing
annotation never certifies a no-start.

We ask what these *fixed lists of starts* could support. The binary
channel is a design alternative. It assumes the timing information
and all other observations carry no extra difference between the laws
at a given history. Holding a model's start probability fixed does not
establish this in real whales.

## The best-case benchmark

Imagine that, in advance, the observer knows which of the two answers
the rhythm favors. Under the balanced null its prediction matches half
of returns. Force the cue-favored form on one return in ten, leaving
the others at chance. The match probability becomes .55. This artificial
scale is motivated by [#2806](../../theories/current/planted-answer.md).
It encodes a different perturbation from copying a whole rhythm.

| Test at 5% false alarms | Fewest binary outcomes for 80% power |
|---|---:|
| Independent, .50 to .525 | 2,471 |
| Independent, .50 to .55 | 617 |
| Independent, .50 to .60 | 153 |
| Best pair with conditional odds ratio between 9/11 and 11/9 | **614** |

The last row is a separate challenge to our first calculation. The
odds ratio of .55 against .50 is 11/9. Give the observer every possible
advantage within that constraint. Either direction is allowed, each
risk can change with the entire history, and the test knows the two
laws. Conditional on each identical past, only the form law may differ.
The observer can stop early. Even so, **613 outcomes give power below
79.988%**. With 614, take independent risks .472542 and
`11p/(9+2p)` and reject at 311 or more successes. The false alarm
probability is .049998812 and power .800055523, rounded. The
[calculation](bounds.md) encloses the optimum from both sides.
It makes no claim that a fitted predictor will attain either optimum.

Two counterexamples delimit this statement. A five-point change from
.01 to .06 exceeds the odds cap. On 433 independent trials, rejecting
at nine successes already gives power over .9999 at size below .033.
Also, two individually fair bits can agree with probability .99 under
one law and .01 under another. Their marginal odds are identical.
The conditional odds in the second step break the assumption.

## What fits on the released schedules?

[Assayag, Gero, Paradise and Diamant's S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Gubnitsky et al.'s S04](../../SOURCES.md#s04-may-recordings)
are previously examined Dominica Sperm Whale Project and Project CETI
materials. We checked 3,933 CSV rows and 847 first-sheet rows across
30 workbooks. The main calculation uses 3,043 rows from one tag per
earlier date and 515 rows from the 19 primary May sheets with binary
roles throughout. It covers 16 calendar dates, with 31 March and
1 April 2015 grouped for the omission check. A local focal mark stands
in for B and any nonfocal mark for A. Tag clocks are proxies for arrival.
This is a deliberately permissive count. The qualifying status of
individual encounters, continuous coverage and independent animal
identities have not been established.

For each A end use the interval from one second later, exclusive, to
eleven seconds later, inclusive. In the first allocation take the next
available issue and reserve ten seconds. In a second allocation discard
intervals with no listed B start *before* selecting. This gives hindsight
a privilege unavailable in a real forecast. In either allocation take
the earliest finishing compatible interval. It cannot block more
subsequent choices than any later finisher. An independent prefix
optimization verifies the counts.

| Schedule | Triggers | Fixed windows | With a B start | Best disjoint count with hindsight | Best without 2 March 2015 |
|---|---:|---:|---:|---:|---:|
| Main | 2,118 | 761 | 408 | 433 | 289 |
| Earlier nonfocal coda of equal count in the same bout | 1,715 | 644 | 353 | 366 | 238 |
| Also require that earlier coda within 60 s | 1,703 | 641 | 350 | 363 | 236 |
| Include duplicate views and unresolved roles on both sides | 3,028 | 1,069 | 569 | 596 | 452 |

On the main schedule the older table gives 363 of 433 and May gives
70. Using summed gaps instead of printed durations gives 432. The
ceiling on power under the adaptive odds constraint is below 67.20%
at 433, 60.92% at 366 and 79.01% at 596. Even 596 overcounts plausible
observations by including overlapping views and treating ambiguous
marks as possible members of both roles. Erasing **all** role constraints
instead gives 1,199. The result depends on what a labelled role means.

### Try to break the ceiling

* **Uncertain cutoff.** Let each cutoff move separately and continuously
  within ±20, ±100, ±250, ±500 or ±1,000 ms. The main oracle counts
  are 434, 435, 443, 467 and 500. With duplicate and uncertain views,
  250 ms gives 611. On a one-millisecond grid the latter design first
  reaches 614 at ±271 ms, or 541 ms of one-sided extra delay. The
  timing scale is an assumption. A shifted window need not be physically
  admissible. These limits do not cover new unmarked starts.
* **Window length.** At fixed issue, a trigger becomes informative when
  the horizon reaches its first B lag. Until another lag is reached,
  extending the horizon can only exclude schedules. Sweeping these
  breakpoints covers every positive common length. The main maximum
  is 687, above the necessary count. With the earlier nonfocal donor
  it is 577, or 574 with the 60 s restriction. The search used the
  starts, so the maximizing length is unsuitable as a fresh prediction.
* **Release on resolution.** Keep the first issue and the full ten-second
  right to respond, but release at the end of the first B coda after
  it has started. A window with no listed start stays reserved for ten
  seconds. Use the earlier donor and exclude B active at issue. This
  yields 642 listed starts in 974 issued forecasts, compared to 342
  in 634 under fixed reservation. Requiring a whole new A after
  release plus a second leaves 413. These are alternatives proposed
  after seeing the counts.
* **Repeated windows.** Counting each different first return once gives
  an upper limit of 660 for that active-screened donor schedule.
  It exceeds 642 because an ongoing window that will stay empty can
  block another issue with a later response. For instance, with issues
  at 0 and 5 seconds and the only B at 11, the first ten-second
  reservation blocks the second. Counting overlapping forecasts as
  independent chances to read the same target would inflate the evidence.

### Separate exclusions at issue

The [plan](plan.md#review-clarification-on-26-december-2026) described
two exclusions. The first implementation applied the onset exclusion
on top of the active exclusion in `quiet`. We kept that combined column
and reran the onset exclusion alone in both readers.

| Exclude a cue if… | Screen | Cues | First eligible, immediate release at B end | Distinct possible answers |
|---|---|---:|---:|---:|
| B is active at issue, including either endpoint | `active` | 1,633 | 642 / 974 | 660 |
| B starts anywhere from A onset through issue, inclusive | `onset_only` | 1,330 | 429 / 738 | 444 |
| Either condition holds | `quiet` | 1,330 | 429 / 738 | 444 |

The table uses the primary grouping and earlier comparison. Within each
of the ten grouping and comparison combinations, the last two screens
gave identical counts. They can differ if B starts before A and lasts through issue.
Conversely a B starting during A and ending before issue passes the
active screen alone. A known first onset with an unknown end still
counts. Only rules needing that end stop the stream after that answer.

### Which ends start the wait?

[@abarsegov's independent check](https://github.com/DenisSergeevitch/whales2human/pull/3315#issuecomment-8089564422)
with OpenAI Codex used the same archived clocks and role proxies. It
recovered 342 / 634 under ten-second reservation, 642 / 974 at immediate
release, 533 / 854 after one extra second and 660 distinct candidates.
The [analysis, proof and replays](https://github.com/abarsegov/whales2human/blob/725b55fa717f5d00482a6f39001d9fe6c77d3e85/experiments/release-budget.md)
take our 614 requirement as given. The extension compares a hold after
a scored answer with the same hold after **every** B, even one outside
an active forecast. Both use the 1,633-cue `active` row above.

| Wait | First eligible after scored B | Hindsight maximum | First eligible after every B | Hindsight maximum |
|---|---:|---:|---:|---:|
| 0 s | 642 | 660 | 642 | 660 |
| 0.5 s | 602 | 619 | 567 | 585 |
| 1 s | 533 | 547 | 421 | 439 |

The first rule reserves an answered interval through the scored end
plus the hold. The second also requires enough time since the last B
end at each issue. Maximizing the count with future timings, the last
holds compatible with 614 are about **550.1 ms** and **357.9 ms**
respectively. At 551 ms for scored B and 358 ms for every B, only 613 fit.
Equality at the exact boundary allows release. This precision describes the
tables. No detector was timed. Without 2 March 2015 the immediate
first-eligible count is 405 and even the hindsight maximum is 416.

Replacing an open, unanswered forecast at a newer eligible cue can
reach these maxima on the listed streams. At 0.5 s after scored B,
804 of 1,572 forecasts were superseded. For 86 of the 602 targets
also caught by the first-eligible rule, a different A supplies the
prediction. Such interruptions cannot count as verified absences.
This changes the question and leaves the fixed-window result intact.

The end-dependent counts are descriptive. If a response's form changes
its duration or the future schedule, the observed count is not a hard cap
on other paths. A fixed schedule can be used as a simulation benchmark.
An unconditional impossibility claim needs a bound valid on all paths.
We do not combine this analysis with an estimate of the actual rhythm
effect.

## A blind audit can change what is knowable

Now condition on **known responses** whose forms can be missing. This
is a separate independent-window experiment. Suppose 90% of forms
are readable in each of two equally frequent rhythm directions. The
selection can favor different forms in the two directions. In a
worst-case comparison this can make a true shift from .50 to .55
completely invisible at every sample size. Equal coverage rates alone
cannot fix that.

Randomly recheck an independent fraction of the missing forms. Keep
the origin of each recovered label. Assume correct recovery and
preserve all the missing flags. The [two-sided certificates](followup.md)
give these minima for uniform size at most .05 and guaranteed power at
least .80 over the allowed selection mechanisms.

| Recheck probability per missing form | Minimum independent responses | Expected successful audits at that count |
|---|---:|---:|
| None | No finite count | 0 |
| 1/4 | **801** | 20.025 |
| 1/2 | **678** | 33.9 |
| All | **617** | 61.7 |

If the origin flag is erased, even the half-audit can lose
identification. A fixed quota, imperfect rereads, unknown timing or
missing entire responses require separate analysis. These numbers
describe a benchmark for auditing and acquisition costs. They do not
estimate 90% coverage on the recordings.

## What changes for a new collection

1. Ask only for a steward-approved upper count of distinct, answerable
   form opportunities and the corresponding count without the dominant
   encounter. [The count screen](gate.py) requires no labels. An
   audit shortfall excludes a uniform guarantee. For a
   [known pair of mechanisms](followup.md#keep-the-flag), 100 responses
   can already give over 99% power. Reaching a threshold leaves the
   question open.
2. Freeze how soon a forecast can start again. Require a measured
   end-recognition delay inside and outside active forecasts. Specify
   which ends start the wait, keep each B target unique and log
   interruptions separately. Do not choose a window by looking at
   held-out starts.
3. Preselect the recipient and the earlier comparison. Verify source,
   echoes, arrival, history and follow-up. Separate missing starts from
   missing forms. If the latter can be recovered, retain a random blind
   component with a recorded sampling probability and provenance flag.
4. Only a complete simulation or equivalent analysis of both comparisons,
   held-out uncertainty, selection, repeated animals, missed calls and
   all failed draws can justify opening an unused batch. No such
   authorization or result follows here.

See [the question guide](../../theories/current/coda-choice-summary.md)
and [the earlier power work](README.md#what-is-inherited).
