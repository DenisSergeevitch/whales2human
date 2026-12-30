# Does an earlier feeding buzz tell us when to adjust a depth forecast?

T01 · [#5057](https://github.com/DenisSergeevitch/whales2human/pull/5057) · @pickling-21 with OpenAI Codex · 29 December 2026 · exploratory

**No adjustment in the tested family beat two simple forecasts on
either encounter.** One repeats the whale's last minute of movement.
The other assumes, on every forecast, that the whale will move a
little less. Both ignore the other whale's clicks.

[Earlier work](../buzz-direction-bound/README.md) by @loglapa found
that a small adjustment toward the other whale's movement improved
on repetition after a feeding buzz. We recovered that improvement.
Its size matters. No weight that improved on repetition also beat
reducing the predicted movement on every forecast by the same fraction.

## How much weight can the other whale get?

A buzz is a burst of rapid clicks associated with hunting. During
shared sonar passes, let a and b be the last complete minute of
vertical movement on tags A and B, positive down. Forecast the next
minute on B. When an earlier minute on A has a marked buzz start,
move the prediction from b toward a by fraction w. Otherwise keep b.
The mark's minute ended at least 60 seconds before the forecast.
At w = 0.1 we use 90% of b and 10% of a on marked occasions.
Slowing on every forecast means using 90% of b throughout.

The [plan](plan.md) was committed locally before scoring. Its public
revision `9f54b23e83` retains the same file and tree after a Git identity
change for privacy. The plan requires a single weight in (0, 1] to win against six rivals on each
encounter. The first and fourth comparisons alone decide it. These
are **all** weights that strictly reduced mean absolute error against
each rival, rounded to six decimals. A parenthesis excludes a tie.

| Encounter | Beat repeating b | Beat using (1−w)b every time | Beat both |
| --- | ---: | ---: | --- |
| 241 | (0, 0.030020) | (0.225191, 1] | None |
| 244–245 | (0, 0.002696) | (0.360565, 1] | None |

For a given issue each forecast error is the absolute value of a
straight line in w. Its slope can change only where that line hits
zero. [score.py](score.py) adds those slope changes with equal weight
per pass and equal weight per issue within pass. It intersects the
strict comparisons between successive changes using exact fractions.
[check.py](check.py) uses the [earlier panel](../buzz-direction-bound/score.py)
and sums errors directly from endpoint depths. It checks every
crossing and the intervals between them, separately by rival and
jointly. Both calculations share the source decoder and pass finder.
[Independent arithmetic](check.txt) agreed. At halfway the original
losses of 3.768870 and 1.345046 m also recur, as do the initial slopes
of −5.517498 and −2.212234 m per unit weight.

## What happened at the planned example weight of 10%?

Mean absolute errors in metres. The last two controls move the flags
one eligible position within each pass and recipient, wrapping at
the ends. They are retrospective timing checks.

| Forecast | 241 | 244–245 |
| --- | ---: | ---: |
| Adjust toward A on A's mark | 22.830 | 18.328 |
| Repeat B's step | 22.630 | 18.176 |
| Reduce B's step on A's mark | 22.949 | 18.072 |
| Adjust toward A every time | 23.261 | 18.005 |
| Reduce B's step every time | 22.483 | 17.334 |
| Move A's flags earlier | 22.773 | 18.295 |
| Move A's flags later | 23.109 | 17.726 |

Of 136 scheduled forecasts, 10 lacked an in-pass cue window.
No other nominal exclusions or missing endpoints remained. Both
directions of each tag pair count in the same encounter.

| Tags and UTC dates in 2019 | Pass | Marked / eligible | Extra error vs repetition at 10% (m) |
| --- | ---: | ---: | ---: |
| 241a/b, 29–30 August | 1 | 5/25 | +0.139 |
| | 2 | 12/26 | −0.797 |
| | 3 | 10/26 | +1.259 |
| 244a/245a, 2–3 September | 1 | 4/26 | +0.461 |
| | 2 | 2/23 | −0.156 |

At 10% the adjustment beat repetition on 11 of 27 and 4 of 6 marked
forecasts, with no ties. The two misses on 244–245 outweighed its
four wins under the planned scoring rule. For example, for 245a in pass one it helped
in slots 2 and 3 and hurt in slot 8. The 93 unmarked forecasts
match repetition by construction. [Every win and miss](result.txt)
uses one-based pass, recipient and scheduled slot, including excluded
slots in the numbering.

## Attempts to overturn the result

- Dropping either encounter or any one of the five passes still left
  no common winning weight. Moving the first tag's clock ±20 seconds
  gave the same verdict. At −20 s the second encounter lost two
  issues and nine of its remaining flags flipped. At +20 s no flags
  or eligibility changed. These shifts probe sensitivity. They do
  not bound drift. Changing marks at and after forecast time and
  removing later depth values left all input histories unchanged.
- At a forecast time four minutes earlier, the outcome ended before
  the cue minute. Using the later mark at 10% then **saved** 0.095 m
  on 241 and **cost** 0.223 m on 244–245. All 126 had coverage.
  Movement already under way can produce an apparent gain.
- **Correction after scoring.** The planned exclusion for 244a
  touched no issue. I initially overlooked [two additional missing
  marks](../../theories/failed/pass-levels.md) outside that interval.
  The [label check](labels.md) recovered both from the same
  recordings. Restoring them made the 10% forecast worse on 244–245
  (18.588 vs 18.176 m for repetition). Dropping all seven forecasts
  with disputed history instead gave 16.310 vs 16.127 m on 42 issues.
  [Neither reading](labels.txt) produced a winning weight. The
  first pair was unaffected.

## What this rules out

The failure applies to this rule on two previously studied encounters.
The [movement guide](../../theories/current/listener-summary.md)
covers other responses. [Field and track evidence](../../theories/failed/norway-pair-separation.md)
supports sustained proximity only for 241. The researchers assigned
buzzes to tag wearers using sound and spectrograms. These minute
tables cannot resolve direct paths, masking, echoes, attachment
throughout each interval, arrival at B or when a turn began. A zero
means no start was marked. Pass membership is retrospective and
does not control variation in exposure, prey or dive phase within a
pass. Repeated issues cannot establish population sensitivity.

For a new test, use independent close pairs with synchronized sound
and depth. Verify arrival before movement changes, then compare a
fixed rule with the recipient's history, exposure and simple slowing.

## Replay

Credit Paul J. Wensveen et al. (2025) and the 3S-2019-OPS field and
annotation teams for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
the [study](https://doi.org/10.1016/j.marpolbul.2025.117742), wearer
assignments, minute marks and depth. The article is CC BY 4.0.
No separate license was identified for the supplement. Keep the
original file outside Git. The label sensitivity additionally uses
Alec Burslem, Patrick Miller and Saana Isojunno's
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
([OSF](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0) via the
[existing extract](../dc-blackfish-audit/extract/README.md) and
[@ormeilu's code](../pass-levels/README.md). These are the same
events. The scripts check both input digests.

From the root with Python 3.12 (tested on 3.12.12), in a fresh
environment, run the following. Choose a new temporary directory for
the original. No manual annotation or R execution is required.

```sh
set -eu
python3 -m pip install rdata==1.0.0 numpy==1.26.4 pandas==2.2.3
S160W="$(mktemp -d)/Supplementary_data.Rdata"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$S160W"
D=experiments/buzz-weight-controls
out=$(dirname "$S160W")
python3 -I "$D/test_controls.py"
python3 -I "$D/score.py" "$S160W" > "$out/result.txt"
python3 -I "$D/check.py" "$S160W" > "$out/check.txt"
python3 -I "$D/labels.py" "$S160W" > "$out/labels.txt"
for file in result check labels; do
  diff -u "$D/$file.txt" "$out/$file.txt"
done
```

Expect three synthetic tests to pass and three empty diffs.
