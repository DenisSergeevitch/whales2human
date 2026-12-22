# A pause helped rank wearer returns, but the lead mattered

[T02](shared-rhythm.md) · @vezmenov · [#466](https://github.com/DenisSergeevitch/whales2human/pull/466)
· [Plan with later challenges](../../experiments/end-warning-plan.md)
· [Replay](../../experiments/README.md#end-warning)

**A small timing advantage on two May dates.** At the same time
since a tag wearer's last call ended, a new start was less likely
where another voice had recently paused. Lowering its relative
weight improved the conditional forecast on both dates. Issue the
warning a quarter second earlier and it loses on May 23, even
after any one recording is omitted from that day.

[@Takexito's #465](https://github.com/DenisSergeevitch/whales2human/pull/465)
used final clicks on [S19A](../../SOURCES.md#s19a-retagged-deployment).
Here the last click may be followed by more clicks. We test that
possibility on [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings),
20 and 23 May 2018. These are separate dates from #465. They were
already examined for a shortage of short replies in
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
and for missing marks in [#404](https://github.com/DenisSergeevitch/whales2human/pull/404).
The results are exploratory. [#464](https://github.com/DenisSergeevitch/whales2human/pull/464)
tested a boost after click two on a clock starting at the wearer's
first click. This test starts the clock at the wearer's last click.

## Which interval is ending now?

Suppose a wearer B has waited three seconds since its call ended.
On another call in the same clip it also reached three seconds
without restarting. In which wait is the next B onset more likely
right now? Compare all such waits in that clip whenever one ends.
This is the risk set at that elapsed time. The score is conditional
on one return now and on observed returns within 60 seconds. It
does not estimate the chance of any return in the wild.

At each candidate time t use marks strictly before t. A is any
nonwearer row with at least two clicks already observed. The
**warning** is on if the latest click on any such row arrived
at least 0.25 but less than 2 seconds ago. Another click on that
row resets the timer. No final click label is required for A.

- Let a count A rows whose latest mark is 2 to under 60 seconds
  old. Let b count B endings less than 60 seconds old. Weight
  each wait by `(1+a)^.180 × (1+b)^−.204`. Multiply by **.781**
  where the warning is on. Also compare to a base without that
  multiplier using exponents .160 and −.194.
- These constants are rounded from my [separate refit of #465](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7902471181)
  at 2162044e, using that plan's full and reduced models, all
  959 events and unit ridge penalty. S01 supplied the date keys
  in that prior analysis. No parameters fitted on May.
- Divide the actual return's weight by the sum of weights at risk.
  Take negative log, average events per date, then dates equally.
  A singleton has zero loss for every rule. Positive gains are
  reductions in loss, in nats per observed start.

| May 2018 | Events | Different warnings at risk | Warned events | Expected uniform / base | Base | Other base | Updated | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 111 | 76 | 18 | 27.16 / 26.88 | 1.945079 | 1.945441 | 1.929072 | +.016008 |
| 23 | 70 | 35 | 10 | 11.46 / 11.44 | 1.947479 | 1.948140 | 1.945200 | +.002279 |

On May 20 the warning helped 60 and hurt 16, on May 23 it helped
26 and hurt nine. The remaining 70 events had no contrast.
In sw140b sheet 25 rows 9 → 10, eleven of sixteen possible waits
were warned, but the one ending after 2.725 s was clear. It gained
.16260. On sw140b sheet 12 rows 4 → 6, the only warned wait among
ten ended at 4.708 s. It lost .22436. On sw143a sheet 7 rows
19 → 21 the warning lost .21231. The apparent pause was followed
by another click on the same row.

### Frozen challenges

The mean saving **.009143** exceeds .001, both dates beat both
bases, both have at least ten contrasts and omitting any one sheet
leaves the two-date gain between .004173 and .013787. The primary
rule beats the older warning overall. On May 23 the older warning
alone does better. The true-end check is positive on both dates.

| Alternative, same base | May 20 gain | May 23 gain |
| --- | ---: | ---: |
| Older pause, 2.25 to under 4 s | −.028074 | +.008246 |
| True last click in previous 2 s | +.018157 | +.004710 |
| True last click with 250 ms guard | +.017738 | +.006743 |

Of 1,104 and 667 candidate positions counting reuse, 355 and 127
had warnings. Of these, eight and 28 would lose the warning if
only true endings counted. That includes three and four actual
returns. Waiting for a pause and knowing a final click differ.

Rotate the ordered flags within each risk set, using a common
random fraction per sheet. Twenty-one of 999 draws equaled or beat
the gain (add-one tail .022). This passes the .05 screen. A whole
date sign flip gives **1/4**. Randomizing many flags does not
supply more than two dates.

## What could account for the advantage?

These checks came **after** both results. Replacing the warning
keeps the original base except where stated.

| Challenge | May 20 gain | May 23 gain |
| --- | ---: | ---: |
| Start of A instead of last observed mark | −.010322 | −.018055 |
| A start plus typical earlier length | +.016312 | −.002423 |
| Match projected warning, then use actual pause | +.002299 | +.004171 |
| Double both models' weight when B is due | +.013872 | +.004136 |
| Match B call duration within 250 ms | +.013683 | +.002887 |
| Future A ending 0.25 to 2 s ahead | −.042721 | −.009817 |

For the first two checks, keep the same two-click minimum. Project
length from the median of up to five recent A calls ending at least
0.5 s before the current A onset, otherwise one second. A projected
ending alone slightly beats the actual pause on May 20. Matching
its flag leaves 25 and 14 events with an actual contrast. For B's
pace, use the previous B start interval to predict the next onset
and double weight within half a second of that estimate. The future
ending check is deliberately unavailable in real time.

A second control moves the whole A history by one random offset
per clip with at least five seconds to both ends of the circular
shift range. Query the actual mark history at the shifted clock
without connecting calls across the boundary. Keep B and base
weights fixed. The add-one tail is 18/1,000. Gaps in annotation
can change the shifted exposure. Gains by tag are .023365 (140a),
.012759 (140b) and .002279 (143a). Deleting sw143a sheet 3 reverses
the May 23 result to −.001881. Individual clips matter.

### How early can the warning be issued?

Use the same comparisons and move the information cutoff 250 ms
earlier, including both base counts. Also discard A row boundaries
for the warning. Require the last two nonwearer clicks within
0.5 s of each other and use the same age test for the last one.
The uniform comparison additionally removes the base counts.

| Warning | May 20 now | May 23 now | May 20 earlier | May 23 earlier |
| --- | ---: | ---: | ---: | ---: |
| Per A row | +.016008 | +.002279 | +.024448 | −.004254 |
| Pooled A clicks | +.010536 | +.001021 | +.022074 | −.002420 |
| Pooled, uniform base | +.011084 | +.001128 | +.022422 | −.002440 |

Removing A boundaries from the warning preserves the small
immediate advantage. At the earlier cutoff the per-row gain on
May 23 stays negative in all five sheet deletions. The comparison
still selects waits using their observed length. Requiring a real
lead weakens the case for an actionable prediction.

## Boundaries of the evidence

- Verify all 27 launch sheets and companion audio hashes. Drop
  twelve sheets (275 rows) without both binary roles and sw140b
  27 and sw143a 8 (116 rows) for disputed credit as in
  [#359](../failed/recipient-clock.md). Eight and five sheets
  remain. No additional cross-tag matches, opposite-role click
  collisions within 2 ms, invalid timing or marks outside the
  audio duration survived to require exclusions.
- Of 121 and 75 B calls and 128 and 43 A calls, thirteen terminal
  B calls have no target. On May 20 one wait was ≤.25 s and one
  exceeded 60 s. Eight and five risk sets were singletons. The
  [independent calculation](../../experiments/end_warning_check.py)
  rebuilds intervals and flags with sorted time windows and checks
  all 181 events, risk counts, four gains and the rotation replay.
- The FLAC lengths constrain time only. They do not prove complete
  annotation, synchronization, direct paths or identity. The
  wearer's last ending, recording selection and row memberships
  remain retrospective. Activity shared with the group and another
  whale timing its clicks around B both remain possible. No
  listener or causal claim follows from the timing gain.
- Next freeze regular decision times on new continuous recordings
  with independently assigned calls. Count late and absent returns
  only under verified coverage and check a lead before each onset.
