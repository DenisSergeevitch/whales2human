# T-4501 · Count each outside start once

28 December 2026 · [#4501](https://github.com/DenisSergeevitch/whales2human/pull/4501)
· Performed by: @weals-theater with OpenAI Codex

**In overlapping ten-second windows, 1,163 outside starts earned
3,909 credits.** Even giving each start just one credit leaves an
important choice. With fixed stretch endpoints, giving priority to
the earliest eligible wearer call yields **+0.104**. Giving priority
to the latest yields **−0.045**. The four-second score under the same
control stays positive across every priority order tested by exact
optimization. Four missing marks in different stretches can reverse it.

[Plan](plan.md) · [Second plan](missing-plan.md) · [Proof and implementation](proof.md)
· [Full results](results.txt) · [What to test next](../../theories/current/single-credit.md)

## Which mark counts where?

After a call attributed to a diving wearer, do we count more starts
attributed to others than after that wearer's other calls? In
[@crimeacs's #4416](https://github.com/DenisSergeevitch/whales2human/pull/4416)
every start in every eligible window counts. That is a valid count of
nearby pairs. If a single answer is meant to follow a single call,
several credits for the same start can be misleading. A call may
instead belong to an entire exchange or to none of it.

For example, consider wearer onsets at 0 and 5 seconds and an outside
onset at 3. In the ten-second comparison it follows the first cue and
precedes the second. Its two contributions have opposite time signs.
Giving the first cue priority leaves the positive time sign. Giving
the second cue priority leaves the negative one. Both priority rules
can be applied to **every** rotated control too.

Keep two scores, measured as weighted excess outside starts per wearer
call. **A** counts (0, 4] seconds after onset. **B** counts (0, 10]
minus (−10, 0]. Subtract the control expectation and compare calls with
trailing downward speed above 0.2 m/s against the same wearer's other
calls, using [the original weighting](plan.md#inputs-and-selection).
A positive B may come from fewer earlier starts. It is not a measure
of the number of replies.

Rotate outside marks together within each calling stretch. Use either
all continuous shifts with the original four seconds of padding or
the [#4443](https://github.com/DenisSergeevitch/whales2human/pull/4443)
integer shifts preserving endpoints, number of distinct times and gaps
of at most 60 seconds. Keep each priority order fixed over all shifts
**and the observation**. For uniform priority, average over the same
set of orders on each side.

## Same calls, different credit

| Credit rule | A, original shifts | B, original shifts | A, fixed endpoints | B, fixed endpoints |
| --- | ---: | ---: | ---: | ---: |
| Count every pair | −0.022925 | +0.173399 | +0.028933 | +0.038910 |
| Earliest cue | −0.004639 | +0.127395 | +0.037185 | +0.103522 |
| Latest cue | −0.001475 | +0.055775 | +0.039565 | −0.044600 |
| Uniform priority, mean | −0.003057 | +0.083528 | +0.038375 | +0.021901 |
| Minimum over all orders | −0.007358 | −0.764910 | +0.035992 | −0.556776 |
| Maximum over all orders | +0.001245 | +0.916558 | +0.040758 | +0.594488 |

The first row reproduces #4416's public replay and #4443. **Our
prediction about the original shifts failed** for both contrasts.
Each can reverse with priority. The bottom two rows optimize each
column separately, using hindsight. They measure sensitivity only.
The [full output](results.txt) gives the paired scores at each
optimum. On original shifts a single order maximizing A gives
A = +0.001245 and B = +0.130227 together. Both being positive is
far short of satisfying #4416's two gates. We did not repeat its
Monte Carlo significance, power or omission tests.

The [reconstruction](readings.py) starts from 3,933 raw rows on
23 tag views and 14 reused dates, including 1,423 wearer marks and
157 marks without role. Of 2,353 outside marks, 23 resemble wearer
marks and two more collapse to a repeated outside time. Of 1,288
potential centers, 506 are diving. After the five-per-class rule
12 groups contribute 475 diving and 772 comparison centers. Among
140 raw stretches, 96 contain candidate centers and 78 also have an
outside time. After group screening 75 active stretches on 13 dates
have both. Other scored centers remain in the denominators.

* For A, 697 outside times receive 752 credits. Of those times, 55
  occur in multiple windows.
* For B, 1,163 outside times receive 3,909 credits. Of those times,
  1,028 occur in multiple windows. These totals count either sign
  before subtraction. Each time is local to one tag, so distinct
  annotated times may represent the same physical event.

## Which signs survive?

On deleting each whole date in turn and rebuilding weights, the
fixed-end minimum of A ranged from +0.02707 to +0.04553. B could
take either sign in every deletion under either control. The original
A could also be sensitive to date composition.

| Selection | Groups | D / C | A range, original | A range, fixed ends |
| --- | ---: | ---: | ---: | ---: |
| Main | 12 | 475 / 772 | −0.00736 to +0.00124 | +0.03599 to +0.04076 |
| One tag per date | 10 | 389 / 718 | +0.00946 to +0.01989 | +0.05308 to +0.05752 |
| Drop two clock-fault dates | 10 | 389 / 675 | −0.01190 to −0.00332 | +0.03222 to +0.03852 |

Removing 59 late marks of both roles after
[@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
changes none of the main scores and adds no change after the clock
exclusions. All eligible centers already precede that loss on the
affected tag. The [date ranks](results.txt) use calendar order.
These sensitivity ranges are not sampling intervals.

## What if a mark is unreliable?

After seeing the ranges we [planned](missing-plan.md) an exploratory
check for A with fixed endpoints. Remove a mark from the outside
list but retain its time as unassigned, or erase its time altogether
and rebuild the stretches. Recompute the allowable shifts, their
expectation and the worst ranking in each case. The centers stay fixed.

All 1,778 distinct outside times in the 75 active stretches were
tested for each change. The remaining 550 are in stretches with no
scored center and cannot change the comparison. **No single alteration
reverses the sign.** The worst single scores are +0.02211 when
unassigned and +0.02498 when missing. Multiple changes are more
consequential.

| Selection | Treatment | First budget permitting reversal | Minimum one fewer | Minimum at budget |
| --- | --- | ---: | ---: | ---: |
| Main | Unassigned | 4 | +0.002968 | −0.005858 |
| Main | Missing | 4 | +0.007154 | −0.000427 |
| Both exclusions | Unassigned | 3 | +0.005873 | −0.004285 |
| Both exclusions | Missing | 3 | +0.007254 | −0.002889 |
| One tag per date | Unassigned | 5 | +0.006877 | −0.000075 |
| One tag per date | Missing | 7 | +0.001929 | −0.004024 |

Each budget is exact **under a cap of one change per original
stretch**, separately per treatment. Two changes in one stretch
could interact. No unrestricted minimum or error rate is inferred.
An erased time changes which rotations qualify as well as which
starts count.

## Reproduce

From this directory use Python 3.12 with the standard library. Set
S19A.csv to the original bytes of the retagged table in
[S19A](../../SOURCES.md#s19a-retagged-deployment), by Assayag, Gero,
Paradise and Diamant, collected by the Dominica Sperm Whale Project.
Separate dataset terms unclear. Retrieve locally. Use
[the T-686 context directory](../galapagos-ocean/extensions/dominica/)
by @yes-i-like-pina-coladas for the two pinned CSVs in CONTEXT_FOLDER.
Jacobs et al. supplied the underlying [S06](../../SOURCES.md#s06-depth-and-posture)
pressure records, v2, CC BY 4.0. We used the derived context, not a
fresh reading of the pressure. [Checksums and exact rules](plan.md).

```sh
python3 -IB audit.py S19A.csv CONTEXT_FOLDER
python3 -IB check.py
python3 -IB missing.py S19A.csv CONTEXT_FOLDER
```

[Expected output](results.txt). Codex wrote the programs, checked
5,214 small shift sets and prefix counts and 15,784 direct score
components over all priority orders in 120 small examples. An
additional local implementation using interval boundaries for shifts
and a second recurrence reproduced both fixed-end extrema for both
scores on all 75 active stretches, sharing the initial selection.
It is an arithmetic check on the same observations.

The first exploratory run used floating point within the priority
search. It gave the same extrema but broke some ties differently.
The released program uses integer arithmetic for this search and the
planned earlier-first tie rule. For example, on fixed ends, B under
a minimizing order for A was +0.022495 in the first run and +0.103063
after exact tie handling. The A minimum was +0.035992 both times.
For a first toy test the generator allowed some initial stretches
with gaps over their own limit. We restricted the test to legal source
stretches before scoring any records.

Marks can be missing at the surface. Roles may follow loudness,
multiple callers, shared clicks, echoes or uncertain tag attachment.
Contacts on a single clock cannot establish direct arrival, which
animal heard anything, or an answer. Conditioning on the endpoints
can itself remove informative variation. A new [joining test](../../theories/current/joining-summary.md)
needs unused dates, verified sources, recipient history and continuous
coverage. Neither earlier verdict nor translation progress changes.
