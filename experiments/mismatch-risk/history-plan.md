# T02 · Does an unexpected opening predict another?

@mansurkadimov with OpenAI Codex · [#1305](https://github.com/DenisSergeevitch/whales2human/pull/1305).
Third exploratory test of an opening warning after the
[failed transfer](../../theories/failed/mismatch-risk.md). The previous
cue already used B1 and B2. Move the prediction back to A3 and define
both departures against the history of the whole excerpt. Unlike
[#73](../../theories/failed/opening-instability.md), use both directions
and both intervals separately. [#1267](https://github.com/DenisSergeevitch/whales2human/pull/1267)
also considers typical pace, including periods between starts.

All panels already seen. Primary is the seven [development days](plan.md)
of S01, with each date held out in turn. Apply the model from all seven
to the [six other S01 dates and separate S04 panel](transfer-plan.md)
and separately to [S19A sw103a](plan.md). Same exact tags, sheets,
checksums, exclusions and overlap rules as linked. Group May by day.
No fresh confirmation or assumption of different whales across days.

## At the third mark of A

Within exact REC or sheet take consecutive starts P (role B), A
(other positive role), up to 5 s apart. P3 must precede A1 by at
least 100 ms. Require unique starts and three marks each, no other
start from A1 through A3. Exclude an opening if another row has a
mark within 2 ms of any of its first three by decision time.
For each role take **all** such uncontested, unique-start openings
whose third mark precedes A1, including P, regardless of turn order.
Require three or more for each role. No joining recordings. Use only
the annotation prefix available at A3. Roles and boundaries themselves
are retrospective. No independent arrival, identity, path or hearing
evidence. Nonfocal S04 may pool animals. Report focal B separately.

For each of two gaps use the median log duration m and median absolute
deviation d in that role's history. Flag a departure if either absolute
log residual reaches max(log(1.25), 2d). Apply the same frozen rule to
B's next opening using B's own reference. Describe faster/slower by
the sign of the largest absolute qualifying residual (first wins ties).
Expect more B departures after flagged A. Descriptively count same
and opposite signs. Also check if P was already unusual versus all
older B openings (at least three), before A began.

Condition scoring on the very next annotated start after A3 being
uniquely B, at least 100 ms later and within 5 s of A1, with B3 by
1 s from B1 and an uncontested opening through B3. Report attrition
by warning. No conclusions about starting, waiting or silence.

## Forecast and attempted disproof

Both may be in a variable part of the exchange. Use 25 nearest
training turns, Manhattan distance on the four log medians, four
deviations d, two signed P residuals, log P1 to A1 delay and log
count of all starts in the 10 s up to and including A1. Ties by A
CSV line. Baseline p = (B departures + 1)/27. As before, move 10%
toward the binary warning. Compare Brier loss averaged equally over
scored dates. Rotate flags back one scored turn within excerpt and
ordered roles, wrapping, singletons fixed. Also compare to the mean
loss across every circular offset within each group. These controls
break adjacency but can preserve bout differences.

Require ≥20 warned and ≥20 ordinary scored turns over ≥4 dates with
both, otherwise inconclusive. Require gain ≥.005 over baseline, positive
after each date deletion with refitting, and lower loss than both
controls. Failure retires this forecast. Later panels cannot rescue
it. Report pooled counts, daily results, examples and independent CSV
recount. No tuning. Run from root with the prior inputs and xlrd 2.0.2.

```sh
python3 -I experiments/mismatch-risk/history.py S01.csv S19A.csv ROOT --rows
```
