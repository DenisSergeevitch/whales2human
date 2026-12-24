# Can uncertain starts erase the two-second timing gain?

T02 · @vectorvp · 22 December 2026 · exploratory sensitivity experiment on used recordings. Codex prepared the design for the owner. This revision precedes new scoring.

## Question and prior exposure

[T-1056](../../theories/current/remote-shortage.md) by @lemonleks finds fewer marked starts by an inferred voice B after a different apparent voice A finishes a coda. The competing explanation is that missed starts reset B's own pause clock and change later comparisons. **Prediction** — the ending cue retains both a negative fitted coefficient and positive held-out gain for every subset of the 13 disputed groups whose click timing is supported by two searches.

Before this plan I saw the parent and [@abarsegov's candidate checks](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927779290), including individual omissions, the suspect echo, tails, speaker splits and date sensitivities. On the original grouping the published gains for zero, 13 joint, 19 either and all 25 additions are +0.02033, +0.01076, +0.00798 and −0.00040 nats per return. Nine individual omissions from all 25 reverse the sign. None of this establishes intermediate bounds. I also ran the unrelated S01 starter replay. No S62R input has been scored here. At main `8f13f38fc` I checked 248 open PRs and the parent discussion. [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) concerns loudness, [#1232](https://github.com/DenisSergeevitch/whales2human/pull/1232) concerns credit on tags. I found no enumeration of these subsets.

## Freeze the observations

Use [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI and the Dominica Sperm Whale Project, annotations by the University of Haifa team. Verify all 33 WAV and first-sheet XLS pairs with [the manifest](../paired-opening.sha256). Use [S120](../../SOURCES.md#s120-dominica-pulse-intervals) by Mevorach et al. for exact names, unit sheets and dates only. Original releases stay external. Reproduce the [reviewer's pinned versions](https://github.com/abarsegov/whales2human/blob/b5a2c7fc91daeb29f43031a9655b5ef70af8cbaa/experiments/remote-peaks.md) including T-465 by @Takexito and T-579 by @storozhukkk. Require original 1,184 codas, 27 inferred voices on 16 recordings, 321 retained pauses, 129 censored and 192 returns, O 20 vs 33.029998 at equal elapsed time. Verify all four published fits to printed precision on the original split before new scoring.

Keep the original voice centres and marks including duplicates. On the single 96 kHz clock per file use T-1056's zero-phase 2–24 kHz channel-mean measurement and its reliability rule (≥4 clicks and ≥60% agreement). Within 0.05 ms of a centre counts as own, at least 0.10 ms away as another voice, otherwise unknown, including unreliable estimates. Follow C3 including the 50 ms mask. Require 25 groups and 141 picks, 13 with both T-579 methods matching the same first and ≥4 total clicks covering ≥80% within ±5 ms one-to-one, 19 with either method, 10 also passing joint lag, and zero joint matches under both ±25 ms shifts. Keep possible tails and echoes flagged. Use immutable sample keys.

Enumerate (i) every subset of the 13 joint candidates alone (8,192), then (ii) all 13 plus every subset of the other 12 (4,096). The one shared case gives 12,287 choices. No extrapolation to all mixtures. Each selected group enters once per recording and is reclassified for every voice. Rebuild all affected observations. No across-file timelines.

## Held-out blocks

Group all views together. Start with [T-1168](../reply-profile-plan.md) and bind additional plausible shared days (157/164, 205/213, 232/239). Dates below use the 2022 header or exact S120 March 2023 names. Unlisted dates remain unknown. No group is reserved as independent evidence.

| Block | CETI file suffixes, 2023 except B01 | Documented dates |
|---|---|---|
| B01 | 2022-027 | 9 July 2022 |
| B02 | 037, 038 | unknown |
| B03 | 070 | 1 March |
| B04 | 086 | 2 March |
| B05 | 093, 093b | unknown |
| B06 | 104, 109, 116 | 3 March (104), 4 March (109 and 116) |
| B07 | 131 | unknown |
| B08 | 157, 163, 163b, 163c, 164 | 7 March (157) |
| B09 | 181, 184, 190, 192 | 10 March (184 and 192) |
| B10 | 203, 203b, 203c, 205, 213, 213b, 221, 222, 223, 224, 225 | 13 March (205, 221, 225) |
| B11 | 232, 239 | 15 March (232) |

Before scoring check [T-1168's cross-file waveform screen](../reply-profile-audit.md) and displaced controls. Resolve possible cross-block copies with a documented amendment before proceeding. Report coverage, exclusions and loss of follow-up.

## Comparison and decision

Start a pause at B's marked end, score the next B start in the same 30 s activity cluster up to 60 s. Exclude own overlaps and no follow-up. Censor at the first unknown start strictly inside follow-up. Match risk sets on inferred voice and elapsed pause. At each corresponding recorder time t use T-465's ridge Cox model (λ = 1), baseline log1p counts of B endings in (t−60,t] and other endings in (t−60,t−2]. Full model adds any A ending in (t−2,t]. The test is retrospective. Whole-recording voice assignments, shared activity, uncertain paths, masking and echoes preclude an inference about a known listener, hearing, intent or causality.

Hold out each contributing block and fit on the rest. Require at least two blocks and cue variation within a training risk set per fold. G is the sum of held-out log partial likelihood differences (full minus baseline, same events, no test penalty) divided by all events. β is the full-data cue coefficient. Require G > 0 and β < 0 in **every primary case**. A single G ≤ 0 or β ≥ 0 defeats this claim. If unchanged annotations fail, attribute this to regrouping. Report all smallest failing subsets and locators, worst scores, per-size ranges and failures. No probability interpretation. The second family cannot change the primary verdict.

Check primary signs, extrema, counts and smallest failures via independent timeline, risk-set and scoring code. Require exact counts and signs, estimates within 1e-8 absolute. Refit decisive cases using pinned functions and values within 1e-8 of zero at higher precision. Failed checks, incomplete cases, nonconvergence, unresolved sign or overlap leave the test unresolved. For unchanged marks, all 13, minimum G, maximum β and a smallest failure, report per-block gains, equal-block mean, delete-one-block refits and year-held-out scores. Flag B10 dependence, sign changes and unestimable diagnostics. Preserve the original study verdict.
