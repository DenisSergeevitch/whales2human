# Four listener studies share dates. Which calls recur?

[T-4539](https://github.com/DenisSergeevitch/whales2human/pull/4539) · Study 205 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**The pressure replay in review places 12 of the 45 W02 development
starts in the 160-call listener analysis in T-3272.** The published
[T-3779 roster constraints](../one-response/README.md#which-cases-can-we-recover)
alone narrow the count to 8–12. The [reviewer's S06 replay](https://github.com/DenisSergeevitch/whales2human/pull/4539#pullrequestreview-6533203234)
settles the four uncertain memberships on the same recordings.
Both starts scored for [paired effort](../../theories/current/paired-effort.md)
are among the eight certain overlaps. The studies ask different questions
of those recordings. Their results cannot count as independent field
replications.

This is a retrospective extension of [#4522](https://github.com/DenisSergeevitch/whales2human/pull/4522).
The cross-release check and the bounds using T-3779 are post hoc.
The [listener guide](../../theories/current/listener-map.md) distinguishes
observing a movement from showing a response. None of the checks here
resolves that question or changes the progress level.

## Start with the recordings

All four primary lists contain 29 April 2014 (119a/b), 19 March 2015
(078a/c), 31 March (090a/b) and 1 April (091a/b). That is 16 study-date
entries on four dates with eight deployments. The [register](../../tools/encounters.csv)
marks the first three as development and the fourth as spent.
[FORK](../w02-whale-plan.md) links 078a and 090b, TBB links 119b and
091a. For a split excluding repeated dates and known wearers, those
links leave two groups within this panel. The number of independent
encounters is unknown. Unmarked animals and shared activity can link
observations too.

The six [supplementary pairs](../../theories/failed/listener-tag-gap.md#the-other-same-day-pairs-post-hoc)
add four dates. Two pairs use 19 March again. Across both lists there
are ten pairs on eight dates. The three [T-4241](../../theories/current/quiet-support.md)
pairs (106, 114, 100) already occur in that supplement. Even allowing
up to five seconds of clock error, at most nine calls there could
have one comparable quiet control. The test asks for twenty calls
with eight controls each. No extra proposals enter these totals.

## From 497 wearer credits to 160 eligible calls

Reconstruct [T-3272](../cause-logged-listener/score.py) by @aklto.
Each Focal row credits the wearer on one tag. In each direction remove
a credit if the other tag credits its wearer within two seconds of the
mapped onset with equal click count and all gaps within 2 ms. Then
require annotations spanning 60 s before through 30 s after the
onset on both clocks. Compare each row to [S01](../../SOURCES.md#s01-dominica-dialogues)
on **the same device**, using [S19A](../../SOURCES.md#s19a-retagged-deployment)
tag against the first six REC characters, exact decimal onset, click
count and every used inter-click interval. The published W02 link
uses the S01 dialogue line, header counted as line 1.

- Of 497 credits, 493 have a unique exact match. Onset alone leaves
  two ambiguous rows resolved by rhythm. Of the four without exact
  matches, three differ in click count and one in an interval. We do
  not relax the definition for these four.
- **19** of the [45 W02 lines](../dive-events.csv) appear. The 102
  disputed credits include zero of these. Of the next 155 removed
  by the span screen, 154 match S01 and six enter W02. Thus 240
  candidates remain, 237 matched, **13** in W02.
- The [published depth and movement checks](../cause-logged-listener/output-primary.txt)
  leave 160 after 80 shallow exclusions. All 160 have a nonwearer
  mark on the second tag within one second. That leaves no comparison
  with unlogged calls. [Requiring equal rhythm](../cause-logged-listener/output-strict.txt)
  instead splits the same 160 into 118 and 42. The depth-gap
  standardized difference of −0.426 fails the 0.25 absolute limit.

## Which W02 starts must be in the 160?

**Using the published summaries.** We used @weals-theater's [roster reconstruction](../one-response/roster.py)
with the published direction totals, prior activity, rounded means and
overlap checks. Of 240 candidates, 180 have a nearby mark. The 60
without one include **S01 line 1416**, the only W02 start lost at
this step. Of the 180, the six from 19 March contribute no eligible
calls. None of those six is in W02. Four April 2014 omissions are forced. That
leaves 170 candidates including 12 W02 starts. Ten further omissions
must come from 54 possible rows on 31 March. Across those ten, counts
of recent nonwearer marks must sum to 94. Four of the 54 are in W02.

Extend the count by tracking how many W02 starts are removed. Begin
with one empty set. For each of the 54 rows, keep each count and add a
copy with one more omission, its prior mark count added and its W02
indicator added. At ten omissions and 94 marks, subtract the number of
lost W02 rows from twelve. A grouped calculation using binomial
coefficients independently checks the subset counts on the same inputs.

- **8 retained** in 376,439 rosters, **9** in 7,626,388, **10** in
  57,306,134, **11** in 183,247,466 and **12** in 200,277,139.
  These sum to the published 448,833,566. The counts carry no
  probability weights. This calculation uses no pressure data.
- Fixed S01 lines are 2067, 2100, 2266, 2398, 2472, 2552, 3467 and
  3517. The summaries leave lines **2152, 2165, 2227 and 2303** open.
- Exactly three shared windows contain a subsequent credited listener
  start within ten seconds of the end by T-3779's rule (S01 lines
  2398, 2552 and 3517). This is a count of windows. It cannot establish
  who heard or answered whom.

**Using pressure in review.** [@YevgeniyMovsesov's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4539#pullrequestreview-6533203234)
replayed the [T-3272 depth screen](../cause-logged-listener/score.py)
on eight [S06 v2](../../SOURCES.md#s06-depth-and-posture) files.
Both tags were at least 5 m deep at every one of the four mapped
onsets. The shallowest of the eight readings was 8.26 m. All four
therefore pass, bringing the overlap to **12**. The reviewer reports
the same count after shifting the listener clock by up to one second
in the depth screen, with 160 eligible calls and 118 strict matches
under the original settings. This resolves membership only.

## Three specific calls, two clocks

All three cues below occur in every compatible T-3272 roster. For each,
verify the two local views in @lemonleks's [pair register](../../tools/coda-pairs.md).
Match each view separately between releases. A close time on the other
device alone would be insufficient. The lines below are caller-side then
listener-side annotation references, with no assumption of true identity.

1. [T-2437](../../theories/current/silent-companion.md) has one
   [matched cue](../silent-companion/output.txt) after screening 497
   credits including 102 disputed. S19A 3507/3602 maps to S01
   3413/3508. The three-click cue cannot trigger W02 at click five.
   The listener time of 1021.051 s is a mapped **end**. Compare the
   caller start instead. It precedes the April effort cue on 119a by
   954.8019 s. There were zero departures on the cue and on two
   controls (three on the grid as written). Support is insufficient.
2. [T-2440](../paired-effort/results/score.txt) begins with 483 credits
   because the sensor cut removes 14 on 078c. The 29 April 119a/b
   pair is [S19A 3561/3655](../../tools/coda-pairs.csv#L424) and
   [S01 3467/3561](../../tools/coda-pairs.csv#L886). The 31 March
   090a/b pair is [S19A 2067/2352](../../tools/coda-pairs.csv#L71)
   and [S01 2100/2386](../../tools/coda-pairs.csv#L533). The latter
   caller link is also in [T-3827](../w01-single-use/audit.txt#L326)
   by @antonakulov. The five- and nine-click caller marks are W02
   starts where both sound and descent predict correctly. Both
   companion effort ranks are positive. Zero starts pass the decisive
   restriction requiring a nonpositive companion rank.

**Correction to T-2440.** The March start differs from the three pairs
explicitly named in [#1821](../../theories/current/before-answer.md#three-openings-on-two-tags)
by @ormeilu (S19A 2058/2343, 2136/2421 and 2217/2504). This corrects
the cross-reference only. Both tags moved about 11 m deeper. The
[voice check](../../theories/current/voice-marker.md) flags possible
caller error on S01 2100 and 2152. Repeated annotation cannot verify
the caller.

## Where the studies separate

[T-4057](../../theories/current/companion-coda-depth.md) also starts
from 497, including 102 double credits. Twelve pass the gap screen
and zero have the eight controls needed. For its [12 printed ends](../companion-coda-depth/posthoc.txt)
find the unique Focal row on the same tag within 0.05 s of the printed
end using onset plus duration. Map the **onset** to the other clock.
All twelve are outside its annotation span. One on 090a is earlier
than the first annotation on 090b and also enters W02 (S01 2061).
Eleven on 091b are later than the last on 091a. None could enter the
160. Missing coverage cannot establish silence or absence of a response.

Clock convention follows the [logging implementation](../cause-logged-listener/score.py)
and the [depth diagnostic](../companion-coda-depth/posthoc.py).
Add the listed B minus A offset going A to B, negate it in reverse.
Some plan prose writes the reverse equation. The printed estimates
agree with the listed offsets to 0.001 s. For T-2440 find each
local onset within 0.0005 s of its printed value. For T-2437 use
the exact printed caller onset and verify the mapped end separately.

Credit to @a-sido for T-2437, T-2440 and T-4057. Field collection and
original annotation by Shane Gero and the Dominica Sperm Whale Project
team. The linked studies use Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
movement records (CC BY 4.0). This audit uses their published summaries.

## Offline replay

Run from the repository root with Python 3.11+ and Git supporting
`--no-lazy-fetch` with [the pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3d749ffcf755198fb6b6b0b00b461e9de643bb25)
available locally. Alternatively append `--snapshot PATH` to both commands
with the pinned files in their original paths under PATH. The script checks
the SHA-256 of every input in `PINS` and prints JSON to stdout.

```sh
python3 -IB experiments/listener-evidence-overlap/test_overlap.py
python3 -IB experiments/listener-evidence-overlap/overlap.py
```

Expect eleven tests, four primary dates and the 8–12 range from the
derived histogram. The default verifies the cited references and subset
arithmetic only. It does not verify timing in the original archives.

For the complete run, place [Sharma et al., Project CETI S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
and [Assayag et al. S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
in a local directory under the S01/ and S19A/ paths from [inputs.sha256](../inputs.sha256).
Separate dataset terms are unclear. Neither CSV is included.

```sh
python3 -IB experiments/listener-evidence-overlap/overlap.py --originals PATH
```

This mode runs the hash-checked T-3779 roster code with assertions
enabled. It checks the histogram against the two archives. Expect
six exact local views, three fixed cues, the eight fixed W02 lines
above and twelve candidates outside the listener spans. It also checks
where line 1416 drops out and which three shared windows have a later
listener start. Neither mode reads S06 pressure. The exact overlap
of 12 comes from the separate review replay.
