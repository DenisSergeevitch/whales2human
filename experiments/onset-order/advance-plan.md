# T02 · Could a longer fourth gap precede the joint split fives?

@Nafarion with Codex · 2026-12-22 · [#1224](https://github.com/DenisSergeevitch/whales2human/pull/1224).
Exploratory extension of the [15 pairs](shape.md). I know their rows and
outcomes, W03, #16 and #272. I have not scored the rule below. This is
an audit of the interpretation of the fourth-click result on reused data.
Keep all earlier failures. No claim of independent replication.

## Are the 15 changes at all?

For each role of each original dual split five, take its previous annotated
start within 16 s in the same REC, with no substitution. At the earlier
target onset require a unique previous start and its first five clicks
already present, else that history is unknown. Report prior split prefixes,
ordinary W03 regular prefixes and other prefixes. Split categories use
only the first five observed clicks. Do not silently turn unobserved
history into a switch. Locate which of the 15 enter the forward test.

## Forecast before both returns

Reuse [the same S01 and S19A views](plan.md), dates, hashes and roles.
Keep 106a, 114b, 119b, 061b, 078a, 085a, 090a together as development,
one view per date. Only 103a is used from S19A, scored separately.
No later S01 dates, alternate tags or reannotations. Use arrival order
on one REC clock. Identities, direct paths and motion are unresolved.

At the fifth mark of each row A, require A is still the unique latest
start across all roles. B is the latest different role beginning in the
16 s before A's start, unique, with its own fifth mark reached by now.
Use the two first-five prefixes, even if more clicks later appear.
Abstain on another row's mark within 2 ms of any prefix mark through
the decision. The cue is A's fourth gap ≥1.10 times the mean of its
first three. A stretch could precede a shift toward the long opening.
This threshold probes a clear change, not an estimated reaction time.

Take each role's first subsequent marked start within eight seconds,
regardless of intervening roles. Stop at the first, with no replacement.
Censor missing returns and tied starts for the same role. Censor any
other row's mark within 2 ms of either return's first five available
marks. Never turn a missing return into silence. Keep shorter annotated
rows as non-split, and separately require ≥5 clicks on both returns.
The main event is **both** next rows meeting W03 exact split-five
criteria with starts ≤250 ms apart. The primary forecast is only for
decisions where neither previous prefix was split. Give separate counts
for zero, one and two prior splits and the subset with two regular
prefixes. Secondary outcomes on the primary rows are both next splits
regardless of lag, and B's next split alone. Report the 250 ms rule
without future conflict exclusion and with both returns >250 ms after
decision. Check A5 truncated inputs and rebuild at ±2 ms non-role-1
clock shifts. Repeated REC outcomes cannot add independent dates.

## Falsification

For each outcome predict from other S01 dates in the same stratum
(previous starts ≤250 ms apart or farther, B regular or not), with
probability p = (hits + 0.5)/(n + 1). Use all seven for 103a. This
accounts for recent alignment and B's opening. Also compare never
predicting a change. For a stretch raise p by 10% of the remaining
probability. Compare the same update using B's own stretch. No tuning.
Report Brier errors averaged by date, gains, omission with refitting and
the maximum achievable gain for any fixed nonnegative update fraction
≤1, as a diagnostic. Rotate A flags cyclically within REC and ordered
roles on scored primary rows by decision time. Use 9999 uniform sets
of offsets including identity, sorted keys and Python Random(1224).
Require ≥30 scores, ≥10 stretches, ≥5 joint hits on ≥3 dates, ≥20 rows
in mixed rotation blocks, gain ≥.005, lower error than both rivals,
positive gain under deletions and stress checks and upper tail ≤.05.
A loss retires this update here. Sparse evidence leaves the biology
open. For any transfer require ≥10 scores and ≥2 positives with gain
≥.005 on 103a. Preserve misses and independently recount.
Replay via `python3 -I experiments/onset-order/advance.py S01.csv S19A.csv --details`.

## Source check after scoring

A stretch preceded both regular-to-split cases but also 23 misses.
[#233](../../theories/failed/inside-opening.md) warns that S01 rows
1783 and 1916 lie inside longer S19A annotations. As a separate audit
only, locate each of the four preceding and four target rows in the
same-date S19A 085a view. Match five consecutive arrival marks to
within 0.1 ms each, using tag seconds across the deployment. List
all matches and within-row offsets. Check whether each A5 really
occupies position five there. Rerun the same decision and scoring
gates on S19A 085a to inspect the two examples only, not to change
the main score or add a date. No new prediction. The S04 May case
has unresolved tracks and lacks these histories in the W03 summary.
