# Plan: does one whale's change of coda type predict another's?

Frozen before computing any outcome. Status: **exploratory** on S01, because
the seven development dates and six later dates were used by earlier work
for other endpoints. I had looked only at column names, row counts, role
counts per tag and whether S05 times increase within a recording. I had not
looked at any type sequence or switch rate.

## Question

Whale A ends a coda whose type differs from A's own previous coda, so A
"switched". Whale B calls next. Does B's coda also differ from B's own
previous coda more often than B's history and the shared bout state predict?

- **Acoustic distinction (cue).** `S_A = 1` if A's latest coda `C_A` has a
  different type from A's previous coda `P_A`.
- **Caller / recipient.** A and B are different local role labels in one
  recording. They are labels, not identified animals.
- **Prediction time.** The start of B's next coda `X_B`. Only codas that
  ended at least 0.5 s earlier are used. The margin covers up to about
  700 m of travel time.
- **Behaviour and horizon.** `S_B = 1` if `type(X_B) != type(P_B)`, where
  `P_B` is B's latest coda before `X_B`. Horizon: `X_B` starts within 10 s
  of the end of `C_A`.
- **Unit.** One opportunity per B coda `X_B`. Dates are the independent groups.
- **Expected direction.** Positive: switching spreads.

## Type

- Primary: click count `n`.
- Secondary: `(n, r)`, where `r = 'R'` if the longest gap is at most 1.5 times
  the median gap. Otherwise `r` is the 1-based position of the longest gap.
- Eligible codas have 3 ≤ n ≤ 12 and every gap between 0.02 and 1.5 s.
  Ineligible codas remain in the time line as calls but cannot serve as
  `P`, `C` or `X`.

## Who qualifies and when to abstain

1. `P_B`, then `C_A`, then `X_B` in time order. `C_A` starts after `P_B` ends.
   `C_A` ends at least 0.5 s before `X_B` starts. `X_B` starts at most 10 s after
   `C_A` ends. `X_B - P_B` start-to-start is at most 30 s.
2. `C_A` is the latest-ending coda by any role other than B that ends before
   `X_B` minus 0.5 s. If any coda of any role, eligible or not, starts within
   the 0.5 s before `X_B`, abstain because the cue may not be the latest.
3. `P_A` is A's latest coda that ends before `C_A` starts, with start-to-start
   gap of at most 30 s. All four codas must be eligible.
4. Possible duplicate view. Abstain if `C_A` has the same `n` as `P_B` or `X_B`,
   every gap is within 3 ms and the starts are within 1 s.
5. One tag per date. Development tags are the seven launch tags in
   `experiments/overlap.py`: 106a, 114b, 119b, 061b, 078a, 085a and 090b.
   Later dates (spent by F04) use the tag with the most rows on that date.

## Models and score

Logistic regression with an L2 penalty of 1.0 on standardised features.
It is fit on training dates only.

- **Baseline (history + shared state):**
  - B's previous switch (`P_B` versus B's coda before it, 0.5 if missing).
  - B's switch rate over its codas in the preceding 120 s (prior 0.5,
    weight 1).
  - The switch rate of all other-role codas in the 120 s before `C_A`
    starts, excluding `C_A`.
  - Log of the `P_B` to `X_B` start gap.
  - Whether `type(C_A) == type(P_B)`, which is the copying state (see
    local t04).
  - Whether `type(P_A) == type(P_B)`.
- **Full:** baseline plus `S_A`.
- **Primary score:** leave-one-date-out over the 7 development dates.
  Compute the held-out log-loss gain in bits per opportunity
  (baseline minus full) for each date, then average across dates
  with equal weight.

## Controls

- **Future placebo.** Replace `S_A` with `S_A+`, the switch status of A's
  next coda after `X_B` starts, relative to `C_A`. B could not have heard it.
  Same models and same opportunities (abstain where it is missing, and
  report both denominators). If the placebo gains as much as the cue,
  shared state explains the link.
- **Within-recording rotation.** Cyclically rotate `S_A` among the
  opportunities of each recording, keeping the order. Use all shifts up to 200
  per recording, sampled evenly. Report the stratified Mantel–Haenszel log odds
  ratio of `S_B` on `S_A` (strata = recording), observed versus rotations.
- Descriptive: `P(S_B | S_A=1)` versus `P(S_B | S_A=0)` by date.

## Decision rule

**Supported (candidate)** only if all of these hold on development:

1. Date-mean held-out gain ≥ 0.005 bits.
2. Gain > 0 on at least 4 of the dates with ≥ 10 opportunities.
3. Exact sign-flip test over date gains, one-sided p ≤ 0.10.
4. Forward gain exceeds the future-placebo gain.
5. Rotation tail ≤ 0.05.
6. Dropping the largest date leaves the date-mean gain > 0.

**Refuted** if the date-mean gain ≤ 0 or condition 4 fails.
Otherwise **inconclusive**. With fewer than 100 development
opportunities, the verdict is inconclusive however it scores.

## Transfer (scored once, model frozen on all development dates)

- **S05 Haifa birth encounter, 8 July 2023.** A different year and
  annotation team, one encounter. Recordings serve as strata. Report the
  gain and the 95% bootstrap interval over recordings. It counts as one
  independent encounter, not as replication across encounters.
- **Six later S01 dates.** Sensitivity only, because F04 spent them.

## Sensitivity (reported, not used for the verdict)

- The secondary type.
- Margin 0.2 s in place of 0.5 s.
- The alternate tags on the development dates (106b, 114a, 119a, 078b, 090a).

## Strongest competing explanation

Bout-level drift. The repertoire changes over minutes, for example at a shift
from one coda type to another during a social phase, so switches cluster in time
for every animal regardless of who heard what. The shared-state feature, the
future placebo and the rotations address this. Annotation errors that drop a
click make a spurious switch. If they cluster in noisy stretches, they mimic
contagion, and the future placebo should expose this too.

## What this cannot show

Even a pass would not show that B heard A, that a "role" is one animal or
that a switch carries meaning. Missing annotation can hide calls, so `P_B` may
not be B's true previous coda.

## Prior work checked

- **Local t04** (copying): outcome = B's next type *equals* A's type. Here
  the cue is A's *change* and the outcome is B's *change* to any type; copying
  state is a baseline covariate.
- **Local auto-20261220-1522**: matched reply → B calls again (continuation).
  Different outcome.
- **#45**: A's count change → B's reply *latency*. Same cue family, different
  outcome.
- **#16 / #17**: switching *into the split-five form* at paired starts
  (W03). Here: any change of type, sequential turns, a 0.5 s heard-by margin.
- **#15 / #38**: click-count copying. **#117**: switch of *which role* calls.
  **#4**: partner's next coda in general. **#34**: tempo following.
- None tests switch → switch contagion.
