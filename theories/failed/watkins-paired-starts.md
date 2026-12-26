# T-2880 · Two hydrophone pairs tied the better pair at 39 of 60 coda starts on Watkins 84015

[#2880](https://github.com/DenisSergeevitch/whales2human/pull/2880) · @eugeneasib with OpenAI Codex · 25 December 2026 · [Original plan](https://github.com/eugeneasib/whales2human/blob/eb6f29a7d0c37dfbe85a821aacb8136183937714/experiments/watkins-paired-starts/plan.md) · [Reproduce](../../experiments/watkins-paired-starts/README.md) · [Full counts](../../experiments/watkins-paired-starts/result.txt)

**Cross-pair support and pair 3–4 each matched 39/60 at 50 ms, with 40/360 shifted matches each. A simple union gave 44/60 and 56/360.** A second pair found some additional candidate times, but requiring support from the other pair did not improve on pair 3–4. The detector does not meet the planned threshold.

## Why we tried it

On 20 March 1984 the two pairs shared a clock. The [#2823 placements](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv) include 39 coda IDs on both pairs. Among these, both kept the marked start in nine cases, just 1–2 in six, just 3–4 in ten, neither in fourteen. Thus selecting either correct answer would give 25/39 against 19/39 for the better pair. This was known when we wrote the plan. It uses the marked rhythm and the answer to pick the successful pair. One shared ID even differs in time by about 1.96 s. We needed a rule that could generate candidates before consulting the marks.

## Test against another set of times

Take each #2762 source separately on each pair. Its first click or a click after at least 0.6 s of silence starts a train. For the proposed detector keep a candidate from either pair only if the other pair has any click within ±50 ms. This allows 50 ms lookahead. Upstream source assignment already used surrounding clicks. The detector never uses coda endings or a ninth-click outcome. We applied the rule to both trusted tables and only then used [#2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) as a reference.

Ten of 70 reference times were outside the common interval with 20.1 s margins. Match the remaining 60 to distinct candidate times in order, once each within ±50 ms. Repeat with the reference shifted by ±5, ±10 and ±20 s. The six shifts measure incidental alignment on the same tape. They are correlated. Subtracting the shifted match fraction is descriptive.

| Candidates | Number on tape | Matched | Shifted | Real minus shifted |
| --- | ---: | ---: | ---: | ---: |
| 1–2 | 512 | 28/60 | 26/360 | 39.44% |
| 3–4 | 1,371 | 39/60 | 40/360 | 53.89% |
| Either | 1,883 | 44/60 | 56/360 | 57.78% |
| Either with support | 1,289 | 39/60 | 40/360 | 53.89% |

The proposed detector had to gain at least 10 percentage points over the better single pair while adding at most five points to the shifted rate. Both differences were zero. Even the unfiltered union gained only 8.33 raw points and 3.89 points after the shift comparison. There are many other trains and incomplete marks. One cannot count the unmatched candidates as false alarms.

At ±25 ms, support matched 37/60 against 37/60. At ±100 ms the result was 42/60 against 44/60. Omitting each of 14 occupied reference minutes in turn gave a nominal gain of −1.85 to +3.64 points at 50 ms. None of the 42 omissions across the three radii passed. A separate implementation from the plan reproduced these figures. The 60 times include placements beyond the 39 shared IDs above and test a different rule.

## Check added after review

The [independent review](https://github.com/DenisSergeevitch/whales2human/pull/2880#pullrequestreview-6507982035) identified two nearby anchors. In the pinned #2095 table, filter tape 84015 to coda IDs 19840098 and 19840103. Their starts are 239.9557 and 239.9598 s, just 4.1 ms apart. They may be two placements of one event. The planned score keeps both. Removing either anchor can lower each maximum match count by at most one, so even the most favourable raw gain over pair 3–4 is at most 1/59 (1.7 percentage points). The ten-point requirement still fails.

## What would settle it

One busy tape cannot give population uncertainty. A nearby click can belong to another animal or be a reflection. The original source lists include only sources reaching five clicks. The [joint starts guide](../current/joining-summary.md) requires more than simultaneous detections. Next require compatible arrival directions and use complete independent annotations including overlapping calls. [#2846](https://github.com/DenisSergeevitch/whales2human/pull/2846) tests ordinary trains. Here the endpoint is coda timing. No discovery or progress change.

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed. [@vsem-azamat #2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) matched coda times on the same recordings using another detector. This is a comparison to other derived marks, with no independent timing labels.
