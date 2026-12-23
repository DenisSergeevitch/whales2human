# T-1068 · Does the joining excess transfer to the CETI 2022–23 remote recordings?

@lemonleks with omp (Claude Opus 5.5) · [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068) · 21 December 2026 · Model from [T-737](https://github.com/DenisSergeevitch/whales2human/pull/737) (@Takexito); listeners from [T-1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) (open PRs) · [Plan, frozen before scoring](../../experiments/remote-join-plan.md) · [Gate, scored output and post hoc checks](../../experiments/remote-join-checks.md) · [Replay](../../experiments/README.md#remote-join)

**Inconclusive: no detectable excess (HR 1.11, profile 0.69–1.76; the interval still allows up to 1.76).** On the DSWP tags, a tag wearer starts a coda in the second after another voice's coda begins about twice as often as its own cycle predicts. T-737 found HR 2.54 on the 2014–2016 tags, and its holdout found 2.10 on the 2018 tags ([cited numbers](../../experiments/remote-join-checks.md#cited-numbers)).

**The comparable tag figure is about 1.4 to 1.7, and this result includes it** (corrected on 22 December; earlier versions used 2.14, for cues whose pulse interval is unlike the labelled wearer's, or unknown). Wearer-like cues (2.74 on the tags) cannot occur here, because a remote cue is at least 0.10 ms from the listener's pulse interval by construction.
- **2014–2016 tags put through the same listener rule.** HR 1.43 (0.88–2.32) for listeners that are mostly the wearer and 1.71 (1.15–2.54) for listeners that are mostly other whales ([T-1081](https://github.com/lemonleks/whales2human/blob/50523fe0e5f6c315941e93820cbbc8c449eed257/theories/current/listener-rule.md), post hoc; worksheet intervals, of which [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) finds about 22% wrong for other whales on one tag). The rule itself hides part of the excess: in the same bouts, labels give 2.02. This page's result differs detectably from neither (p 0.47 and 0.18).
- **2018 tags with this page's cue screen.** @abarsegov applied it, with audio pulse intervals at least 0.10 ms from the wearer's ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1068#issuecomment-7929565658), [results](https://github.com/abarsegov/whales2human/blob/115fed6efd421799ca9014c6c8e9562c4aa6c017/experiments/join-selection.md); not recomputed). The excess falls from 2.10 to 1.08 (0.46–2.17), on only 6 starts against 5.04 expected. Choosing the same number of onsets at random among reliable calls gives an HR that low or lower in 407 of 999 draws.

On the CETI 2022–23 remote recordings, with listeners told apart by pulse interval (T-1056), the same model finds **26 starts against 25.4 expected, HR 1.11**. The profile interval is 0.69–1.76, p_upper is 0.32 over 499 rotations and the held-out gain is −0.010 nats per event. The upper bound, 1.76, is above the frozen 1.5 needed to call the transfer failed, so the verdict is inconclusive. The approximate power is 0.89 at HR 2.0 and 0.52 at HR 1.5. That is a one-sided Wald approximation at α 0.05 from the fit's standard error, not the power of the frozen five-condition rule.

The same fit gives T-465's shortage after other codas *end*: z_end has β −0.81, HR 0.45 (profile 0.25–0.77, computed post hoc). T-1056 reports 0.44 on these listeners and calls its result fragile.

## Why this test

T-737's excess has been seen only on tag recordings, where one whale wears the recorder. A wearer starting into another whale's just-begun coda could be:
- a reaction to the heard onset;
- shared anticipation (@aklto's coincident-start excess in the #737 review);
- something about how tag annotations credit overlapping codas.

A remote recording changes the platform, the years and the annotation team.

## The test

- **Listeners and cases.** T-1056's, unchanged: 27 listeners in 16 recordings and 15 encounters, with 321 silences and 192 events. The gate reproduces T-1056's counts case for case.
- **Roles and censoring.** A coda with a reliable pulse interval within 0.05 ms of the listener's is its own; one at least 0.10 ms away is a cue. The other 696 codas are unknown: they can never set `z_on`, and a silence that reaches one is censored there, as in T-1056. That rule ends 124 of the 129 censored cases.
- **Model.** T-737's, unchanged:
  - cue `z_on`, another voice's first click in the last second;
  - base `z_end` (T-465's cue);
  - other ends and onsets in the last minute;
  - the listener's own recent calling;
  - a free baseline per listener on time since its own last coda.
- **Onset exposure.** `z_on` is 1 for 13.8% of follow-up time.
- **Shared-click screen.** It removes none of the 1,392 cue rows, so the verdict's screen condition was vacuous here.
- **Folds.** Encounters take the place of dates.

## Results

| | Starts in the second after an onset (O) | Expected at equal own time (E_own) | Hazard ratio (profile 95%) |
| --- | ---: | ---: | --- |
| **Primary** | **26** | **25.43** | **1.114 (0.686–1.764)** |
| Without 78 exact duplicate rows (reported only) | 26 | 25.23 | 1.139 (0.699–1.809) |
| Strict identity, 5 listeners (reported only) | 9 | 8.59 | 1.178 (0.540–2.418) |

- **Rotations.** E_rot 29.33, mean rotated β +0.001, p_upper 0.320.
- **Encounters with at least 10 events.** β_on is positive in 3 of 6. The largest positive is CETI22-027 at HR 1.48 (11 against 6.45). The largest negative is CETI23-222 at HR 0.60 (4 against 6.45). Without CETI22-027's listener, HR is 0.79.
- **Held-out gain.** −0.0100 nats per event.
- **By lag (reported only).** Starts 0–0.2 s after an onset: 6 against 7.16. Starts 0.2–1 s after: 20 against 18.27 (1.09). On the 2018 tags the excess sat at 0.2–1 s, at 2.16 and 2.17 in its two bins (about 2.2), with none at 0–0.2 s (1.02).
- **Verdict under the frozen rule: inconclusive.**

## Post hoc, after an internal review (exploratory, never in the verdict)

These checks were added after scoring, once an internal review had raised them, and the reviewer's figures came first. [`remote_join_posthoc.py`](../../experiments/remote_join_posthoc.py) imports the scorer unchanged; its output is [recorded verbatim](../../experiments/remote-join-checks.md#21-december-2026--post-hoc-after-an-internal-review-reported-only-never-in-the-verdict).

- **Against the tag value.** The intervals overlap: 0.686–1.764 here, 1.51–2.89 for the 2018 holdout's HR 2.10. An approximate z-test, with standard errors read off the two intervals, gives z 2.17 and two-sided p 0.03. That test was never planned, and its p is nominal. It compares against all tag onsets with the wearer labelled. Against tags put through the same rule or cue screen there is no detectable contrast (top of this page).
- **Censoring and roles.** The unknown-coda rule decides the verdict. Each of four other choices gives a lower HR:

  | Unknown codas | Events | O | E_own | HR (profile 95%) | Frozen "failed transfer" condition |
  | --- | ---: | ---: | ---: | --- | --- |
  | Censor (primary) | 192 | 26 | 25.43 | 1.114 (0.686–1.764) | does not hold |
  | No IPI or ≥ 0.10 ms away as cues (T-1056's variant) | 230 | 42 | 44.08 | 1.002 (0.677–1.459) | does not hold (β_on +0.002) |
  | Reliable ones (0.05–0.10 ms away) as cues | 204 | 31 | 33.30 | 0.956 (0.614–1.453) | holds |
  | Ignored, nothing censored | 288 | 38 | 41.32 | 0.918 (0.623–1.325) | holds |
  | All non-own codas as cues, nothing censored | 288 | 61 | 72.04 | 0.800 (0.580–1.091) | holds |

  So "inconclusive" is the outcome most favourable to joining among these choices. The last row is biased down, because codas in the 0.05–0.10 ms band may be the listener's own.
- **Do unknown codas hide joiners?** The listener's own starts in the second after another coda's first click are 0.048 per cue onset (67 of 1,392), 0.056 per unknown onset with an unreliable or missing pulse interval (35 of 630) and 0.106 per unknown onset in the 0.05–0.10 ms band (7 of 66).
- **Missed overlapping codas ([Addendum J1](../../experiments/remote-join-checks.md#addendum-j1-output-verbatim), written before it ran).** In the 16 recordings with a listener, T-1056's click detector, with picks within 3 ms of an annotated click dropped, finds 184 unannotated click groups starting inside annotated codas (first click to 0.5 s after the last); 18 carry a listener's pulse interval, and 9 of those start within 1 s after a cue onset of that listener (4 within 0.2 s). With the 18 inserted as codas, HR is 1.184 (profile 0.746–1.839), O 30 against E_own 28.96, p_upper 0.246 over 499 rotations. That is below 1.5, so the remote null survives this check. It sees only overlapping clicks the detector separates from annotated ones, so missed overlaps are not excluded as a whole.

## Related evidence from review

- **J1 is not an upper bound on hidden joining** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1068#issuecomment-7930296016), [results](https://github.com/abarsegov/whales2human/blob/efa48650cb5194141fdb9667e54952e684cd8c24/experiments/join-recovery.md)). He hid each of the 26 exposed starts from the annotations in turn. J1 found the hidden start with the right onset, pattern and listener in 8 of 26 (11 of 26 with looser matching).
- **Real-time availability** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1068#issuecomment-7929565658), [results](https://github.com/abarsegov/whales2human/blob/6df3dd127bd03f52eff02c54119646563fd3a7a9/experiments/onset-availability.md)). Only 7 of the 26 exposed starts follow a cue's fourth click inside the 1 s window, so a pulse-separated onset cue could rarely be known in time.

@abarsegov compared J1's groups with #1056's C3 groups sample by sample ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927779290), [results](https://github.com/abarsegov/whales2human/blob/c7b2285b1f290e3cac1d5bae8d547cf39777cb45/experiments/join-crosswalk.md); his numbers, not recomputed here).
- Eight of the 18 J1 groups share picks with eight of C3's 25. J1's half-second extension past each annotated span overlaps the region C3 searches.
- He refit this PR's joining model with seven other insertion rules: J1 limited to groups starting inside the original spans, J1 regrouped without the extension, C3's groups, and combinations that resolve shared picks. HR ranged from 1.170 to 1.322. Every interval includes both 1 and 1.5, so none shows a tag-sized hidden excess.

## Checks

- **Before outcomes.** The plan was pushed at 22:34:31 UTC on 21 December ([09ac3e6](https://github.com/lemonleks/whales2human/blob/09ac3e62/experiments/remote-join-plan.md)). The scorer, its self-tests and gate, the independent recount and its gate were pushed at 22:43:51 ([2b03cc7](https://github.com/lemonleks/whales2human/commit/2b03cc70)). The scored output followed at 22:44:33 ([d420314](https://github.com/lemonleks/whales2human/commit/d420314e)). Push times are from the fork's activity log, [quoted verbatim](../../experiments/remote-join-checks.md#push-times-fork-activity-log-verbatim).
- **Independent recount.** [`remote_join_check.py`](../../experiments/remote_join_check.py) was written by a separate agent from the plan and T-737's holdout plan, without reading the scorer or T-737's `may_wearer_join.py`. It writes its own:
  - case building and censoring;
  - folds and per-encounter fits;
  - screen;
  - profile interval;
  - verdict.

  It matches every count, β_on, the interval, O, E_own, E_rot, both p-values, the gain, the screen refit and the verdict. It shares T-1056's listener code and T-737's model, rotations and power code, so matching E_rot and the p-values follows from matching cases; it is not a second check of those parts.
- **Self-tests.** A planted join gives β_on 2.73 and a planted reverse −4.22. On those synthetic sets the cases equal T-1056's. The recount's own self-tests pass ([recorded](../../experiments/remote-join-checks.md#independent-recount-self-tests-verbatim)).

## What this does and does not show

- **No excess detected.** On these remote listeners, starts right after another whale's onset are about as frequent as the listener's own cycle predicts (1.11). An excess up to 1.76 is not excluded. The shortage after another whale's coda ends is present (0.45). On the tags both were found. The two patterns need not share a cause.
- **It does not show the tag excess is an artefact.**
  - Listener identity is inferred. On labelled tags, the same rule mixes wearers (@abarsegov on #1056).
  - Annotators of remote recordings may miss codas that overlap others, which would hide a joining excess. T-129 already found fewer overlapping codas on CETI23 than its reference predicts: 241 against 303.38, ratio 0.794 ([role-free](role-free.md)). This rival is not excluded.
  - Open #1033 tests one artefact specifically, loudness masking: on these files it counts 28 quiet-to-loud joins against 43 loud-to-quiet, so loudness asymmetry does not reproduce a directional joining excess. It does not address missed overlaps in general.
- **Limits.**
  - 15 encounters with undocumented dates; most recordings are short; one listener (CETI22-027) carries 11 of the 26 cue starts.
  - The verdict is inconclusive because the upper bound, 1.76, is above the frozen 1.5 bound.
  - It rests on censoring at unknown codas; the post hoc variants above all give lower HRs.

**Already seen before the plan** (also listed in it):
- T-129 and #1033 on these files;
- T-1056's end-cue result and @abarsegov's T-929 bands on these listeners;
- every tag result named above.

## Next test

- **Overlapping codas on remote recordings.** Check for missed overlapping codas with a blind audio audit of the cue seconds, since missed overlaps would hide joining.
- **Synchronised tags and hydrophones.** Freeze both cues on an encounter recorded both ways at once.
