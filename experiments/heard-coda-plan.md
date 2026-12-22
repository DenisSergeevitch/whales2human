# NEW · Does the tag wearer follow the coda it just heard?

@kotlyarovsa (owner) · plan frozen before scoring · 2026-12-20 · agent: Claude Code chose the question, wrote the code and checks under the owner's authorization · parents [W03](../discoveries/paired-starts.md), [T02](../theories/current/shared-rhythm.md)

This is a written plan, preserved as the first commit of the branch. No relation between the codas of two whales has been computed by me at this commit.

## Question and the two explanations

When another whale's coda reaches a tagged whale, does it predict **how long the wearer's next coda will be**, beyond the wearer's own previous coda? Coda duration ("tempo") is the behaviour. Sharma et al. ([S01](../SOURCES.md#s01-dominica-dialogues)) report that whales in exchanges co-vary their tempo. Two explanations predict that.

- **Following (H1).** The wearer adjusts its next coda toward the coda it has just received.
- **Shared drift (H0).** Both whales speed up or slow down together because they share a situation. Neither follows the other's particular coda.

Both explanations predict that the heard coda improves a forecast. They differ in **time order**. Shared drift looks the same forwards and backwards in time. Following does not. The control is therefore the **mirror image** of each forecast: predict the same wearer coda from the wearer's *next* coda and the other whale's coda that arrives *after* the wearer's coda, which the wearer could not have heard. If the heard coda is no more informative than its mirror image, the forecast cannot be credited to hearing.

I checked this logic on synthetic sequences before writing the plan (no whale data). With 40 simulated runs each, the mirror contrast averaged +0.002 under shared drift, −0.002 under symmetric copying, +0.057 when only the wearer follows and −0.043 when only the other whale follows. The plain "unheard coda" control without mirroring was negative under drift (−0.020), so it would be unfair to H1. **Limitation:** if both whales copy each other equally, the process is also time-symmetric, so this test cannot separate symmetric copying from shared drift. It can only detect following that is stronger in one direction.

## What is predicted, when and from what

- **Data.** [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf…5da2`. Seven development dates only for fitting and the decision ([date rules](README.md#which-recordings-count)).
- **Recipient.** The tag wearer, role `1`, as in [W02](../discoveries/dive.md). The tag sits on the recipient, so the arrival of another whale's clicks at the tag approximates arrival at the recipient. This is the reason for choosing the wearer. A role label is local to a deployment and may pool animals.
- **Caller.** Any other role on the same tag file. Times are compared only within one file (`REC` characters 1–9). `TsTo` is the first click and `TsTo + Duration` the last.
- **One view per date**, chosen by the number of eligible targets below, counted from timing and roles only: sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a. Eligible targets: 10, 3, 4, 68, 13, 25, 7 (130 total). 2015-03-02 supplies about half.
- **Target.** A wearer coda *w*. Feature for every coda: natural log of `Duration`.
- **Forward forecast, made at the first click of *w*.**
  - *w⁻*: the wearer's previous coda in the file, whose first click is at most 16 s before that of *w* (the W03 window).
  - *h*, the heard coda: among other-role codas that start after the first click of *w⁻* and end before the first click of *w*, the one that ends last (ties: later row).
- **Mirror control** (uses future information, never a forecast).
  - *w⁺*: the wearer's next coda, whose last click is at most 16 s after the last click of *w*.
  - *u*, the unheard coda: among other-role codas that start after the last click of *w* and end before the last click of *w⁺*, the one that starts first (ties: earlier row).
- **Eligible** if *w⁻*, *h*, *w⁺*, *u* all exist and *h* and *u* carry the same role. Abstentions are counted by the first failing reason: no previous, no next, no heard, no unheard, different roles.
- **Echo guard.** An other-role coda is not eligible as *h* or *u* if it starts within 1 s after a wearer coda with the same click count and all gaps within 2 ms of it. My eligibility count found none on any tag.

## Score, comparison and decision

Ordinary least squares with intercept, fitted on the other development dates and scored on the held-out date (leave one date out).

| Model | Predicts log duration of *w* from |
| --- | --- |
| B | *w⁻* |
| H | *w⁻* and *h* |
| B′ (mirror) | *w⁺* |
| U′ (mirror) | *w⁺* and *u* |

For each target, *k* = (error²B − error²H) − (error²B′ − error²U′). **Gain** G = mean(error²B − error²H). **Mirror contrast** Δ = mean *k*, pooled over the 130 targets. Positive Δ means the heard coda is more informative than its mirror image.

- **Uncertainty for Δ.** Flip the sign of each date's summed *k*. With seven dates this gives 128 exact arrangements. Report the one-sided share at least as large as observed. Under time symmetry, swapping forward and mirror roles within a date is equally likely.
- **Uncertainty for G.** Rotate the *h* values cyclically among a date's eligible targets in time order, independently per date, 999 draws with `random.Random(0)`, refitting every time. Report (1 + draws ≥ observed) / 1000.
- **Breakdown.** Every date's count, G and Δ. Δ and G with each date dropped and refitted. Equal-weight date averages beside the pooled values. All eligible row numbers (header is row 1) and their errors with `--details`.

**Decision, fixed now.**

- **H1 supported** if Δ > 0 with sign-flip tail ≤ 0.05, Δ stays positive when any one date is dropped, and G > 0 with rotation tail ≤ 0.05.
- **H1 fails in this sample** if Δ ≤ 0 or G ≤ 0. A positive G with Δ ≤ 0 means the heard coda forecasts the wearer's next coda, but no better than the time-reversed control. Shared drift or symmetric copying would remain sufficient.
- **Inconclusive** otherwise.
- If fewer than three dates have at least five eligible targets, report a coverage gap whatever the arithmetic. (Four dates meet this now.)

## Secondary checks, reported whatever they show

1. **Same type.** Only targets where *w⁻*, *h*, *w*, *u* and *w⁺* have the same click count. This isolates tempo within a coda type.
2. **Unpaired version.** Score the forward and mirror sets separately, without requiring both for the same target or the same role. Larger, noisier.
3. **Plain unheard control.** Model B plus *u*. Expected to favour *u* under drift, shown for transparency only.
4. **Screening.** Among targets that also have the wearer's coda before *w⁻* (*w⁻⁻*, within 16 s) and a coda of *h*'s role between *w⁻⁻* and *w⁻* (*h⁻*), does adding *w⁻⁻* and *h⁻* to model H improve the held-out error? In simulation this was positive under drift (+0.024) and near zero under one-step copying (+0.001). A null cannot exclude copying with a longer memory.
5. **Other views.** sw106b, sw119b, sw078b, sw078c and sw090b, each a different wearer. Never pooled with the primary view of the same date.
6. **Reused dates, scored once with frozen models.** The six later dates (tags sw091–sw134; tag number read as day of year, which matches all seven documented development dates) were opened for [F04](../theories/failed/dive-state.md), so they are not an unseen test. Fit on all 130 development targets. Score each later date's view with the most eligible targets: sw091b, sw097a, sw100b, sw115b, sw133a, sw134a (14, 5, 11, 3, 1, 4 targets). No setting will be chosen on them.

## What I have already seen

Row counts per tag, file and role. Eligibility counts above, which depend on onsets and durations but not on any relation between whales. One row (3514, sw119b, not a primary view) has `Duration` 1.154 s against a 6.95 s gap in its interval columns. The analysis uses `Duration` as published. From memory, Sharma et al. report tempo co-variation in exchanges on this archive, so the forward association is not a new observation. [W03](../discoveries/paired-starts.md) used some of the same rows for start times.

Planned replay from the repository root, no third-party packages:

```sh
python3 -I experiments/heard_coda.py "$D/S01/sperm-whale-dialogues.csv" --details
```

## Deviations recorded after this commit

- **One-click rows (recorded before any outcome was computed).** The first run stopped because eight rows have one click and `Duration` 0 (rows 187, 866, 1481, 1667, 1908, 2114, 2581, 3652). A single click has no tempo. They are dropped before eligibility. The eligible counts above were computed with them included. The scored counts are reported by the script.
- **Scored count (after the first run).** Dropping those rows gives 131 eligible development targets, not 130. sw061b has 69 instead of 68, with abstentions for different roles falling from 30 to 27 and for no heard coda rising from 169 to 171. On sw085a the target in row 1909 now hears row 1907 instead of the dropped row 1908. Check 6 is fitted on all 131. An independent implementation written from this plan alone matched every count and statistic.
- **Track ID (after the PR opened).** The draft became [#12](https://github.com/DenisSergeevitch/whales2human/pull/12), so this track is T-12. The title above keeps the frozen wording.
- **Post hoc challenges.** After the frozen decision had been printed, `--challenge` added influence, absolute-error and coda-type checks. They are reported in the [result](../theories/current/heard-coda.md). They cannot change the frozen decision. They do decide how far we trust it.
- **Review correction (2026-12-21).** The maintainer found wearer codas credited to the wearer on two tags of one day. `disputed_rows` flags a wearer coda when another tag that day has a wearer coda with the same click count and every gap within 2 ms. A window with a flagged previous, target or next wearer coda is dropped. The frozen numbers stay printed first. The three 2016 tags were mislabelled 2015 here (item 6), and the S19A Date field now supplies the labels. Grouping and scores were unaffected.
