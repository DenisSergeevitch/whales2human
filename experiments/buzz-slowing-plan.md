# T-300 · What does a buzz add beyond slowing?

20 December 2026 · @lazarevtill with OpenAI Codex

The [earlier result](../theories/failed/buzz-level.md#does-the-other-whale-reverse-direction)
had just five informative Gulf matches. In all five, the two rules
picked the same side. I have seen these outcomes, Dominica and the
Norwegian endpoint scores. No date in those analyses can confirm
a new rule. No new matching or archive overlap counts examined yet.

## What would qualify?

Search published data and all new PRs. Require two known wearers,
an audited rapid feeding series on A with the same pulse train on
B, first arrival time on B's clock, no unresolved competitor or echo
and continuous pressure at least every 3 s across [t−240,t+60].
Clock uncertainty and plausible propagation must preserve order
and minute membership. Require acoustic coverage and audited
comparison windows with no A buzz arriving. Omitted annotations,
predicted travel times and near-coincident starts do not qualify.

Use each fresh encounter whole. At t apply the [earlier movement
and turn rules](buzz-turn-plan.md#freeze-the-direction-before-the-turn)
unchanged. A verified arrival during [t−180,t−120) should increase
the chance of reversing within 60 s after t. Earlier slowing, dive
phase or a common prey patch could predict both. Use only completed
histories. Keep separate dates, no fitting. Do not estimate an
arrival effect if nothing meets the acoustic requirements.

## Challenge the archive first

[#385](https://github.com/DenisSergeevitch/whales2human/pull/385)
points to Isojunno et al.'s MaskingIndicators e454459. I have seen
the CSV schema and counts. Focal is constant per tag and FALSE on
182a and 186a. Table 3 marks those whales as nonfocal. Check whether
the 328 FALSE BUZZ rows are actually new views of other whales.
Join on full deployment ID and elapsed start, also check duration
against [S101B](../SOURCES.md#s101b-buzz-tables). Count uninterrupted
runs of finite half-second mean depths on all four instruments.
Even a full five-minute run would still need verified sound.
Do not publish positions, inputs or original rows.

## If there is no qualified sample

Run the following as a **sensitivity analysis only** on the separate
Gulf and two calf dates from [T-300](buzz-turn-plan.md). Keep the
original plots, clocks, one companion vs no mark, continuous reversal
rule, depth and exposure restrictions. April marks are recorder
evidence without source identity. May and Gulf marks are proxies.
Count exclusions. Never pool them or count blank regions as silence.

- Define pace fraction f(u) as absolute depth change over the last
  15 s divided by absolute change over the last 60 s. Smaller means
  more slowing relative to that minute. Before the cue window (u =
  t−180) require ≥20 m in the same direction as the forecast history,
  including ≥3 m in the final 15 s and within 2 m of the extreme over
  those 15 s. This adds a full minute of pre-cue motion. Check f at
  both u and t. The latter may capture a response already underway.
- Match same recipient, direction and exposure category, depth within
  150 m, starting times ≥5 min apart, both fractions within .10 of
  their controls (ten percentage points, fixed before matching).
  Use [the original greedy cost](buzz-turn-plan.md#one-separate-encounter-with-continuous-tracks)
  plus both fraction differences divided by .10. For the calves
  omit unavailable companion covariates and treat exposure as constant.
  Use each endpoint once. Five-minute separation applies within pairs.
- Prefer smaller f(t) at .60 (.50 ties). Multiply the marked side's
  odds by 1.5 and compare conditional Brier error on pairs with exactly
  one turn. Retain the ten discordance minimum, require ≥2 recipients
  across ≥2 fresh dates for a new claim and average by date. No gain
  with support defeats the update. A candidate needs ≥.01 gain, must
  survive each date omission and beat 95% of joint nonzero circular
  mark shifts within each date. Otherwise inconclusive. Record each
  match, including misses. A tie in outcomes offers no ranking test.
- Could our match choices alone hide evidence? Find the maximum
  possible count of discordant pairs without endpoint reuse across
  **all** admissible matches. This uses outcomes only to bound support.
  Repeat dropping the two fraction tolerances, dropping separation,
  and with both dropped. In the Gulf cycle all three mark series
  jointly at every nonzero whole-minute shift. Check ±30 s depth
  alignment. Independently recount from the original sources.
  No extra alignments or controls count as new observations.

Planned replay from the root, Python 3.13, external directories,
`python -m experiments.buzz_slowing ARCHIVES GULF DOMINICA`.

## Decisions after the first run

[Plan](https://github.com/lazarevtill/whales2human/commit/f9bab67c9b5e584f74efdbdbc857154dcefa1e61)
· [scorer](https://github.com/lazarevtill/whales2human/commit/eff4f296885592c86ce52ba6c89fc0b3bc132f9d).
No qualified arrival sample. All 328 nonfocal BUZZ intervals fit
inside same-tag S101B intervals. The longest depth run was 80 s.
The Gulf yielded 18 proxy pairs and May three, each with only one
discordance. Brier .160 to .250 and .160 to .094675 respectively.
The corresponding maximum numbers of informative pairs were two
and three. April yielded none. Keep the result inconclusive.

Two possible objections on these spent data. Could the greedy
algorithm hide cases in which the mark beats slowing? Enumerate
every admissible discordant edge before enforcing non-reuse. Count
which predictor picks the turning minute, with ties separate.
Could the arbitrary file-minute phase exclude the six April
recorder events? Repeat the eligibility check on every whole
second consistent with each event, and separately shift all six
by 20 s each way for the plot uncertainty. Count starts that
qualify at least once and turns, keeping repeated views together.
Use the same limits and no new forecast or claim of replication.

### Precision check after enumerating alternatives

All six nominal Gulf comparisons in which only one minute turned
favor the unmarked side, but five share control 810. At 766 vs 810
the final fractions were only .1824 vs .1796. As a diagnostic perturb
only the bottom whale's depth 15 s before minute 766 by +0.10 m
and −0.10 m. Recompute eligibility, matching and both scores. Report
the perturbation needed for a tie. This post hoc example tests
sensitivity to precision. It does not estimate instrument error.

## Recount and decision

[Alternatives and precision plan](https://github.com/lazarevtill/whales2human/commit/ef532409a67022e314f69f47b6ce9bdd76d5dfd0).
At nominal alignment the six informative Gulf comparisons reduce to
two without reuse. May offers four, at most three without reuse.
The one May win against a contrary movement choice uses a known
example. Moving the Gulf sample by +.10 m reversed the movement
ranking. Subtracting .10 m kept it. No score based on verified arrivals.
[Report](../theories/failed/buzz-level.md#does-the-buzz-add-anything-beyond-prior-slowing).

Codex separately read the CSVs with pandas, joined integer microseconds,
checked containment by comparing each interval to every same-tag
interval and grouped consecutive rows by time differences. All four
counts and maximum runs agreed. Using the [second Gulf reader](buzz_turn_check.py)
and [independent calf extraction](buzz-arrival-plan.md#decision-record),
recalculate the two fractions by separate upward and downward
inequalities. Mask a matrix of pairwise absolute differences with the
matching criteria and successively remove the cheapest row and column.
The initial check included three May pairs in the last Gulf log block.
Separating the logs by date recovered all 18, 18 and 21 Gulf matches
(0, −30, +30 s) and the three May pairs. No scorer change. The depth
change for a tie agreed to 0.1 mm between readings. Branching on each
possible partner or none on the smaller side independently recovered
the simultaneous limits for all four sets of constraints. Scanning
the calf's whole track gave eligible April decisions at 9561–9591 s
for mark three and none for the other five marks. All three nominal
sets of possible comparisons agreed. A clean export reproduced the log
byte for byte with the original pinned inputs.

## The Gulf middle whale at one second

Exploratory after @weals-theater's [#1020](https://github.com/DenisSergeevitch/whales2human/pull/1020)
and [#996](https://github.com/DenisSergeevitch/whales2human/pull/996).
I know the Gulf results, the reported coverage and profile name
sw02_254c. I have seen the schema and no one-second movement scores.
Can the finer profile reproduce the turn in minute 823 and change
the four matched pairs after controlling for slowing? It cannot
recheck the bottom whale's one informative pair. Neither the source
of a plotted mark nor its arrival is verified.

Use the candidate 10:34 local origin on 11 September 2002. Require
a finite unbroken second grid and check against the first 5,851
LATTE samples on C from 11:09:42 at 3 s spacing. In each half
(split after 2,925 samples) require median absolute depth error
≤5 m and 90th percentile ≤15 m as for the other tag clocks. Require
lower median error than both other tracks. Also test the best
integer clock correction in ±60 s on the first half by median
absolute error, ties to smallest magnitude then lower correction.
Report both and abstain for a failed clock. Never optimize on turns.

Use the same grid, eligibility, companion covariates, marks,
exposure strata, matching and errors as above, replacing only
the middle recipient with the 1 Hz profile. Score without further
depth adjustment. Compare eligible decisions, turns and individual
disagreements with the plotted analysis. Repeat subsampling the
profile at the plotted times to separate resolution from alignment.
Keep the requirement for ten informative pairs. Check the labels
independently from the original timestamps. A clock fit within
one encounter cannot establish independent replication.

### After both clocks failed

No movement scored. Zero correction and the early optimum (sample
index −32 s) both missed the 5 m median limit in both halves.
[#996](https://github.com/DenisSergeevitch/whales2human/pull/996)
reports a fixed correction for C from a separate click table and
the #344 plot comparison. This is overlapping evidence. Test only
that specific transfer, adding 15 s to the origin and subtracting
14.76 m from depth. Keep the same gates. No further clock fitting.
If it passes, repeat the planned checks as sensitivity only. Also
retain raw depths on that clock to show the effect of moving the
100 m eligibility threshold. No choice between results.
