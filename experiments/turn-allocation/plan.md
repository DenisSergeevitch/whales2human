# Does an uneven call opening predict a more horizontal turn?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory ·
[T01](../../theories/current/dive-intention.md)

A call recorded on a whale's tag could predict *how it turns*, even
when the amount of turning is unchanged. I expect uneven openings of
another local voice to precede greater horizontal than vertical turning
by the wearer, at comparable opening span. Continued movement, body
position, depth and shared behavior are the main alternatives. [#1307](../../theories/failed/turn-excess.md) measured how roundabout a turn was,
[#31](../../theories/failed/recipient-roll.md) measured banking, and
[#1321](../../theories/failed/depth-order.md) measured depth. I read those
reports and existing methods and knew the prior scores, counts and two-tag
links. I have not scored this new target. Open #1348 studies stereo delay and
turn magnitude on one date, #567 fast starts and bank/turn, #1272
overlap and motion, and #576 buzz duration with heading and pitch.
[#1329](https://github.com/DenisSergeevitch/whales2human/pull/1329)
tests tilt. This forecast uses the contrast between directional components
on the same turn and uses distinct marked coda openings.

## Issue and outcome

Use the [#1307](../turn-excess/plan.md) opportunities and their
[S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture) sources. B is the instrument
wearer. A is a putative other voice, marked non-focal with local Whale > 1
in S19A. The fixed issue is q = 1 s after the marked onset on B. Require
two gaps each at least 15 ms reaching click three by q. Abstain for any
other annotated mark between onset minus 100 ms and q inclusive. Rebuild
marks through q from positive gap slots. Screen B's past through q for
finite pressure and posture and use the same release buffers. Schedule
successive issues at least 4 s apart by onset then row on B. Report missing
sensor follow-up after scheduling and use the same scored dates and rows
for both forecasts. Retrospective role and full-train provenance checks
are separate from these issue rules.

Use heading and pitch samples floored separately on B's clock at q+1,
q+2, q+3, q+4 and q+5. The horizontal component per step is the shortest
heading difference multiplied by cos(mean of the two pitch samples).
The vertical component is the pitch difference. These are local angular
components of the forward-pointing axis, in degrees. Let H and V be the
root-mean-square of their four respective steps. The target is
ln[(1+H)/(1+V)] where the offset is one degree. A higher value means more
horizontal movement relative to pitch. Report H and V separately so that
a change in the contrast is not read as a change in both components.
This measures where the tag points, with no bearing to A or swim track.

The history model uses d, pitch, sin(roll) and cos(roll) at q, signed
depth and pitch changes over 2 and 8 s, signed horizontal and vertical
steps over the preceding 8 s, the same contrast on the two preceding
consecutive 4 s windows, count and age of the last start by role in the
10 s before onset, and span from click one to three. The updated model
adds abs(gap1-gap2)/(gap1+gap2). Expect a positive standardized
coefficient. Compare both with repeating the latest measured contrast.
Train ridge with penalty 10 on summed squared error, standardized on
training rows, unpenalized intercept. Take MSE within date and average
dates equally.

## Groups and guards

S19A at aab40e2, table SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
S06 v2 hashes in [the project manifest](../translator/sensors.sha256).
Use the [encounter inventory](../../tools/encounters.csv) for shared
S01, S19A, S06 and alternate views. Each listed group includes all
simultaneous views. The split is identical to [#1307](../turn-excess/plan.md).

| Panel | Encounter dates and primary B tag |
| --- | --- |
| Development | 2014-04-16 106a, Apr 24 114b, Apr 29 119b, 2015-03-02 061b, Mar 19 078a, Mar 26 085a, Mar 31 090b |
| Later, previously studied | 2015-04-07 097a, Apr 10 100b, 2016-04-12 103a, Apr 24 115b, May 13 134a |

Predict every development date from the other development dates. Fit
later predictions on development only. Always exclude training dates
with B's wearer ID (078a/085a/090b and 119b/097a share IDs). 103a has
uncertain identity. Do not use 091, 133, partial dates, alternate
views for scoring or dates outside the table. No new controls reserved.

Require at least four early and three later dates each with at least
five scored rows and varying cue. Score every nonempty date. A candidate
needs 1% relative development MSE savings, positive later savings, a
positive all-development slope, and lower loss than repetition in both
panels. Require positive development savings after deleting the largest
date from test and training and a better relative gain than the backward
control (motion and prior starts 8 s earlier, target ends before onset).
Require add-one upper tail <= .05 on 999 development tests that rotate
cue within tag and REC, uniform cyclic offsets including zero, sorted
group keys, NumPy default_rng(1307). Report jackknife SE after deleting
each date and refitting. A failed primary forecast on supported dates
retires the specified prediction. Insufficient support is inconclusive.

Check whether movement through issue was already predominantly horizontal,
move samples by ±0.1 s, omit 114b/119b/134a for heading concerns, and use the
[#688](../incoming/audit.py) independent two-tag timing and wearer-credit
screen with decoy offsets. Test decision invariance to deleting later
marks and report reconstructed click trains continuing after issue by
cue class. Attachment after development release cut and throughout
later coverage, clipping, echoes, filtering delay, direct arrival,
masking and perception lack audio verification. Use the receiver clock
without importing emission times. The guard interval separates the
last cue and first outcome sample under the tested offset. Two-tag links
can support source credit without establishing known audibility or
ruling out a response in progress.

Show every row's two forecasts and losses in the private replay output.
Independently replay the eligible keys and target with a scalar check
and recompute date scores. Stop on the planned comparison.

```sh
python3 -I experiments/incoming/fetch.py "$D"
python3 -I experiments/turn-allocation/score.py "$D" --rows "$D/allocation-early.csv"
python3 -I experiments/turn-allocation/score.py "$D" --later --rows "$D/allocation-later.csv"
python3 -I experiments/turn-allocation/check.py "$D" "$D/allocation-early.csv" "$D/allocation-later.csv"
```

D is outside the worktree and contains the verified inputs. Use Python
3.11, NumPy 1.26.4 and SciPy 1.16.2, with numerical libraries limited
to one thread. No source tables or sensor series are redistributed.
