# Can waiting for W01 catch a start that counting misses?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit.
[T-463](../../theories/failed/w01-listener-start.md) scored 267 waits to
38 starts on these seven Dominica development dates. On the same encounters,
a gain in **first** B starts warned about once per A over counting, beyond
B repeating its interval, would distinguish useful waiting from multiple
shots at the same target. Freeze B and the target origin at click nine,
even if B starts before the alarm. Do not restart the wait.

[T-2553](../../theories/failed/w01-focal-listener.md) also used these
recordings. [#1915](../w01-preconfirmation.md) looked inside completed gaps,
[#223](../../theories/failed/advance-warning.md) predicted A's end,
[#501](https://github.com/DenisSergeevitch/whales2human/pull/501) and
[#510](https://github.com/DenisSergeevitch/whales2human/pull/510) compared
matched closing gaps. Here each rule gets one warning or none, including
calls with no slowdown, terminal signals, false endings and late signals.
I saw those reports, the [guide](../../theories/current/ending-guide.md),
[T-240](../../theories/failed/final-slowdown.md), the source headers and
published examples before this plan. No fresh groups or reserved outcomes.
Checked open drafts and [data requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No translation check is at stake.

## Input and fixed opportunities

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag,
Gero, Paradise and Diamant (2026), DSWP recordings, pinned CSV SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Repository terms conflict, no separate table license located. Link only.
One recorder per date as in T-463. Exclude all other tags, partial or
unmapped dates, later records and duplicate views. Keep S01/S06 and
all other views of each date out, including reannotations. No inference
across animals or social units. Use [tag dates](../../tools/encounters.csv)
and [T-1632 intervals](../behaviour-labels/deployments.csv) in seconds,
zero offset. Use Tag exactly, ignoring inconsistent date strings.

| Date | Tag | On inclusive | Off exclusive |
| --- | --- | ---: | ---: |
| 2014-04-16 | sw106a | 9925 | 30598 |
| 2014-04-24 | sw114b | 0 | 23339 |
| 2014-04-29 | sw119b | 0 | 31572 |
| 2015-03-02 | sw061b | 0 | 26738 |
| 2015-03-19 | sw078a | 0 | 35538 |
| 2015-03-26 | sw085a | 0 | 34153 |
| 2015-03-31 | sw090b | 0 | 32423 |

Use exact decimal TsTo and cumulative ICI1 through nClicks−1 in seconds,
stop at first missing or nonpositive interval. Reject a missing REC, Bout
or Whale or onset outside the interval. Use all such starts for history
and targets. Never link roles across Tag, REC or Bout
([T-2595](../../theories/current/one-name.md)). Roles and boundaries are
given labels. No Focal attribution. No waveform, known sample clock,
drift bounds, direct path, independent source separation, motion or
coverage guarantee. Attachment limits are estimates. This tests timing
at a recorder conditional on labels, never reception, silence or identity.

At A's ninth click t require t+10 strictly before off. Use the
[W01](../../discoveries/closing.md) opening. First eight gaps each
at least .015, first two each at most .230. Median of first six in
[.030,.060], using instead six after the larger of the first two if
either reaches .100 (first wins tie). Among other roles choose B with
latest start strictly before t (lowest CSV line breaks ties, header 1).
Require that start within 10 s of t and strictly before A's onset,
and the preceding start of B (same tie rule) 0 < interval <= 30 s
before it. Require no B mark in [A onset,t), to exclude visible overlap.
No check of a later B ending. Count starts exactly at t as too late
for any warning. One case per A. To prevent repeat targets, process
in (t,line) order and retain only the first eligible A per
(Tag,REC,Bout,B role,last B start time). The next B onset in [t,t+10]
is the fixed target, ties by line. Missing is unknown and omitted for
all policies. Report it by W01 alarm status. No waiting for silence.

## Comparisons

At each actual A mark from nine through t+10 inclusive:

* W01 fires once at the first incoming gap >= .100, or abstains.
* Count fires at nine. Also train a single count k from 9 through 41
  maximizing the mean of date hit fractions on the other dates only
  (smallest wins ties). Fire at k if reached, else abstain.
* B's clock predicts its latest onset plus its last start interval.
  Fire at the first eligible A mark at or after this prediction minus
  2 s, even if overdue. Same A and shared bout for all policies.
* For a ceiling only, allow hindsight to choose any eligible A mark.
  Count how many extra B starts even this could catch over click nine.

A warning at u hits if B starts in (u,u+2], following T-463's secondary
horizon. Zero delay for every rule. Count late (B <= u), too early
(B > u+2) and no alarm as misses. Never drop false endings (more than
two A marks remaining), report separately from zero and one or two
remaining, including hits in each. These categories use all subsequent
listed A marks for scoring only. Repeat with a common .100 s delay
added to all warning times including the ceiling (leave choices fixed
including fitted k). No assumed propagation bound.
For a negative control substitute the extrapolated B onset above as
target on the identical scored cases, even if outside the horizon.
Keep choices fixed. This breaks any actual response while preserving
the last B interval and A train.

Primary score is hit fraction per date averaged equally over dates
with observed targets. Compare W01 with both counts and B's clock.
Show misses by line, date scores and leave-one-date-out ranges
(refit on remaining dates, minimum two dates). A useful timing candidate
requires positive gains over all three overall and on each deletion,
positive overall gains with delay, and a larger primary gain over nine
than on the negative control. A nonpositive primary gain against any
rival fails the proposed improvement. Other guard failures or fewer
than three scoring dates are inconclusive. No biological null is tested.
Even five dates have only 32 sign patterns, so these stability checks
cannot exclude a listener effect. The ceiling measures headroom exactly
for these annotations only.

Repeat the main comparison removing [known faults](../../tools/known-faults.csv)
52 and 129 (header 1) from S19A before selection and, separately,
excluding scored cases touching either side of a [second view](../../tools/coda-pairs.md)
(S19A line or other_line in tools/coda-pairs.csv, A, both B history
rows or target), any gap below .015 in those rows or any A and B mark
within .001 s there. The latter is retrospective stress only, not a
guarantee against echoes or shared marks. Do not refill cases.
Erase later marks to verify eligibility and warning times, inject a B
start at t to check the history boundary and independently rebuild
the primary comparison from the CSV.

Run Python 3.11+ from root with the pinned table outside the tree.

```sh
python3 -I experiments/w01-entry/run.py /path/to/retag.csv
python3 -I experiments/w01-entry/check.py /path/to/retag.csv
```

### Implementation notes before scoring, 28 December 2026

The previous B start uses the latest **distinct** earlier timestamp
(lowest line within each tie). A missing or nonpositive gap ends the
usable row prefix, including for the retrospective counts. A date
with no other training date has no fitted score. Do not substitute
click nine. With added delay recompute the ceiling over all shifted
marks, keeping the eligible marks and the three live rules and B clock
fixed. For the control, use zero delay. Refit after each exclusion.
The stricter source check compares A with each of the three B rows
separately. Its 1 ms screen is a diagnostic for coincident labels,
not a bound on missed arrivals or travel time.
