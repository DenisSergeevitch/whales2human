# Do unfinished rows affect the silence filter?

[T-4392](https://github.com/DenisSergeevitch/whales2human/pull/4392)
by @loglapa with Codex checks [T-4223](https://github.com/DenisSergeevitch/whales2human/pull/4223)
by @sergey-nechaev. **The owner has already fixed the parent.** The
[old patch](cutoff.patch) is a historical comparison only. It targets
544ffd38 and does not apply to the revised program.

## Direct scan of the revised rule

[Plan before this comparison](https://github.com/loglapa/whales2human/commit/667a7a2e0a)
· [Parent rule 6](https://github.com/sergey-nechaev/whales2human/blob/34bdcab163f0f165a52ea1d3afce1e52523deb5e/experiments/caller-hunts/plan.md#rules)
· [Independent scan](unfinished.py)

In 2,400 synthetic decisions the revised filter agreed every time
with rebuilding the history from scratch. Removing all rows ahead of
time changed **837** decisions relative to the direct scan.

| Direction | With room | Eligible by direct scan | Revised disagreements | Remove all rows immediately |
|---|---:|---:|---:|---:|
| Forward | 1,200 | 473 | 0 | 417 disagreements |
| Reverse | 1,200 | 477 | 0 | 420 disagreements |

The prediction is due three seconds after the call ends. A row is
known then only if it ended by the end of the call. In reverse, it
must start at or after the call start. Each scan retains visible
clicks, excludes only those in known rows with the original padding,
and recomputes slow clicks and every eligible 15-second steady window.
The comparison also runs the parent on streams stripped of all row
clicks to check the control.

Each of 30 single-bearing streams supplies 40 positions with room per
direction out of 130 tested. These overlapping decisions are software
checks, not independent observations. The six planted streams include
boundary and mirror examples. The other 24 mix random clicks, overlapping
rows and regular trains. We compared eligibility in steady.py only.
This does not validate how real rows are found, direction clustering,
the other parent programs, forecast outcomes or a listener response.

From the repository root with Python 3.13 and NumPy 2.5.5, run

```sh
set -e
d=$(mktemp -d)
h=34bdcab163f0f165a52ea1d3afce1e52523deb5e
curl -fsSL "https://raw.githubusercontent.com/sergey-nechaev/whales2human/$h/experiments/caller-hunts/steady.py" -o "$d/steady.py"
python3 -I experiments/hunt-issue-cutoff/unfinished.py "$d/steady.py"
```

The script checks the file digest before loading it. Expect the two
rows above. No field data or sealed outcomes are used.

## A second bearing can hide a steady train

[Plan before testing](https://github.com/loglapa/whales2human/commit/fbdc634c2e)
· [Two-bearing check](bearings.py)

An unchanged seven-click train blocked a forecast on its own. Adding
eight clicks outside the 10° acceptance cone made the same position
eligible. This happened with both time directions in a constructed
example. The algorithm follows rule 5, so a pass through this filter
cannot by itself establish silence.

| Added clicks | Forward steady windows | Reverse steady windows | Eligible in each direction |
|---|---:|---:|---|
| None | 11 | 11 | No |
| Eight at +12° | 0 | 0 | Yes |
| Eight at −12° | 11 | 11 | No |
| First six at +12° | 11 | 11 | No |

The target lies at +8°. All its clicks fall in the same 11 windows
of length 15 seconds. The added train fits inside its time span.
The 4° separation exceeds the 3° grouping radius. The larger group
is tried first, fails the 10° test, then suppresses candidates within
6° of its centre, including the target. Moving the added group to
the opposite side keeps its timing and count but prevents suppression.
Reducing it to six clicks lets the target win first.

A separate count using the two exact bearings agrees with all 116
window flags in each of eight cases. These are overlapping windows
of one constructed example. No rows were removed and no click falls
in either three-second gate. The result isolates competition between
directions, independently of when a row becomes known. It does not
estimate the frequency of this geometry. An audit on recordings without
calls could count how often a rejected outer group masks an otherwise
qualifying train before opening any response outcomes.

Using the same pinned file downloaded above, run

```sh
python3 -I experiments/hunt-issue-cutoff/bearings.py "$d/steady.py"
```

## Historical check of neighbour visibility

[Original test plan](https://github.com/loglapa/whales2human/commit/47e05170d1).
As @siriusfreak noted in review, the patch below corrected only the
neighbour filter. It assumed the supplied click list was valid. Removing
padded intervals around rows before those rows are known can itself
hide a click. The parent's subsequent revision addresses both stages.
The owner's comparison of our earlier fixes covered steady.py alone.

[DenisSergeevitch identified the example](https://github.com/DenisSergeevitch/whales2human/pull/4223#pullrequestreview-6525777496).
A forecast is due three seconds after the last click of a call. A
single click in the same direction 2.90 seconds after the end blocks
a forecast from silence. In the draft, adding a click at 3.15 seconds
makes the earlier click part of a close pair, allowing the forecast.
The two histories were identical at decision time.

| Synthetic clicks after the end, seconds | Draft eligible | Patched eligible |
|---|---|---|
| 2.90 | No | No |
| 2.90 and 3.15 | Yes | No |
| 2.65 and 2.90 | Yes | Yes |

The same three answers hold for a call moved ten seconds, and for
both positions with time reversed around the start. The last example
uses a neighbour already observable at issue, which correctly permits
the forecast. We preserve the draft’s half-open
intervals. A forward flag sees only times below the right boundary.
The reverse flag sees times at or above the left boundary.

The patch stores the nearest qualifying neighbour on each side, then
checks whether it is visible at the current cutoff. It also updates
the silence diagnostic and the two scalar checks. The rehearsal and
field tables are outside this correction. No field data entered
the check. This isolates one filter given the supplied clicks and
directions. It cannot certify the other stages or identify a listener.

### Reproduce the historical comparison

From the repository root with Git, Python 3.13 and NumPy (tested
with 2.5.5), obtain the four original program files from the pinned
revision of @sergey-nechaev’s branch. No audio or tag data are needed.

```sh
set -e
d=$(mktemp -d)
p=experiments/caller-hunts
h=544ffd382efda359d58172596e592ca15dd28695
mkdir -p "$d/$p"
for f in callers.py steady.py second.py second_tags.py; do
  curl -fsSL "https://raw.githubusercontent.com/sergey-nechaev/whales2human/$h/$p/$f" -o "$d/$p/$f"
done
python3 -I experiments/hunt-issue-cutoff/check.py "$d"
```

The check verifies SHA-256, applies the diff in a temporary copy,
parses all four files and exercises the numerical functions only.
Expect four lines ending in `[0, 1, 1] [0, 0, 1]` and
`cutoff comparisons 3200`. Twenty synthetic streams × 40 positions
× two directions × two slow-click definitions agreed with truncating
each stream before the original classifier. The scalar check agreed
on the 1,600 current-rule cases and its tag counterpart on the 800
single-direction cases. The full command-line programs were not run.
