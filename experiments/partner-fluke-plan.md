# Plan · Does the other tagged whale's call start the listener swimming?

Frozen before any fluking measure was computed near a call. Owner: @siriusfreak. Agent: Claude Opus 5.5 chose the question, wrote this plan and will implement it; a second implementation will recount the decisive numbers. Track ID: `[NEW]` until a PR number exists. Parent: [T01](../theories/current/dive-intention.md); caller check from the voice marker audit ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)).

## Question and explanations

When two whales wear tags on the same day, a call made by whale C is recorded on its own tag and on listener L's tag. Does L, resting near the surface and not stroking, start fluking (swimming strokes) within 30 s more often after C's call than at nearby times, and more often than after a call from an untagged whale heard by both tags?

- **A · A partner's call is a cue.** Onsets after partner calls exceed the listener's local base rate, and exceed onsets after third-whale calls.
- **B · Shared activity, no specific cue.** Calls cluster when the group is about to move, so any call, whoever made it, precedes onsets equally: partner ≈ third-whale > base rate.
- **C · No relation.** Partner ≈ third-whale ≈ base rate.
- **Strongest rival:** a group departure that both whales were already starting. The rule excludes listeners already stroking or descending, and reports whether the caller itself was already stroking.

No PR has used fluking strokes as the outcome. Earlier listener tests used depth, pitch, roll, heading and acceleration magnitude on the same tag files.

## Data

- [S06](../SOURCES.md#s06-depth-and-posture) tag sensor files (`Aw`, `p`, `fs = 10`) for sw14_119a/b, sw15_078a/c, sw15_090a/b and sw15_091a/b. Checksums are those of the Mendeley listing; the [launch inventory](inputs.sha256) covers six of them.
- [S22](../SOURCES.md) per-click IPI table (Assayag et al., commit `aab40e2`) for links, focal labels and voices. Time on a tag: sample index = 10 × `TsTo`, the convention of the [W02 replay](dive.py).
- Days: 19 Mar 2015 (FORK sw078a, TWEAK sw078c), 31 Mar 2015 (PINCHY sw090a, FORK sw090b), 1 Apr 2015 (TBB sw091a, SAM sw091b). 29 Apr 2014 (SALLY, TBB) is a **sensitivity analysis only**: the audit found the wearer label unreliable on that day. 12 May 2016 is excluded because sw133b has no focal labels and a corrupted 12.5 Hz pressure record.
- Exploratory status: all four days have been examined for other movement outcomes by other PRs, and 1 Apr 2015 is one of the six already-scored later dates. I have not computed any stroke measure around calls. This is a first test of this endpoint, not a confirmation on unseen encounters.

## Definitions

**Links and voices.** These are the same as in #71. Two rows on the two tags of a day are linked when they have the same `nClicks` (at least 3), every gap within 2 ms, and offset within ±1 s of the densest 2 s offset window (at least 5 candidates). Matches are mutually unique. Coda IPI = median nonzero click IPI, excluding `65535`. Signature `F_t` = median IPI of focal codas on tag `t` that have no focal credit on the other tag (at least 10).

**Partner cue on listener L.** A non-focal row on L, linked to a focal row on caller tag C, that is not focal on L. Its IPI on L must be within 0.10 ms of `F_C` and closer to `F_C` than to `F_L`. Cue time is the end of the coda on L's clock: `TsTo + Duration`.

**Third-whale cue on L.** A row on L, non-focal on both linked tags, whose IPI on L lies more than 0.10 ms from both `F_C` and `F_L`.

**Episodes.** Within each cue type and listener, drop any cue that starts within 30 s after an earlier kept cue of the same type. Unit: one episode on one listener tag. Report counts per listener, per day and per caller.

**Stroke measure.** `z` = the dorsoventral whale-frame acceleration `Aw[:, 2]`, band-passed 0.1–1.0 Hz (2nd-order Butterworth, zero-phase). Stroke level = RMS over a centred 5 s window. Threshold per tag = 0.5 × the 90th percentile of the stroke level over the whole usable record. **Stroking** = stroke level ≥ threshold.

**Usable record.** Samples from the start up to 60 s before the first point after which the depth stays shallower than 1 m for at least 10 minutes (assumed tag release), and before the end. Samples with NaN in `Aw` or `p` are unusable.

> **Amendment before scoring** (commit after `c814e6c`, before any stroke measure was computed). The release rule above fires at the start of every record, because whales rest within 1 m of the surface for more than 10 minutes. Replacement: the record ends at the start of its **final** run of depth below 1 m lasting to the end of the file, if that run is at least 10 minutes long. Where the [W02 replay](dive.py) flags an earlier suspected release (sw078a 35600 s, sw090b 32485 s, sw119a 33470 s, sw119b 31620 s), the earlier time is used. Usable samples stop 60 s before it. Only depth was inspected to make this change.

**Eligible moment** (applies to cues and to baseline times alike):

- depth ≤ 30 m;
- no stroking from −30 s to −2 s;
- depth change over the preceding 10 s smaller than +2 m (not descending);
- the following 32 s are usable.

Otherwise abstain, and count the abstention by reason.

**Outcome.** Onset = stroking at any sample in (0, 30] s after the cue end.

**Local base rate.** For each eligible episode, all eligible moments on the same tag within ±10 min, sampled every 5 s, excluding moments within 30 s of any partner or third-whale cue. The base rate `p_i` is the fraction of those moments followed by an onset. At least 10 moments are required; otherwise abstain.

## Score and decision

- `O` = onsets after eligible partner episodes. `E` = Σ `p_i`. Exact Poisson-binomial upper tail `P(X ≥ O)`.
- The same for third-whale episodes: `O3` and `E3`.
- Per day: `O` − `E`.

**Support for A** requires all of:

- at least 15 eligible partner episodes;
- `O / E ≥ 1.5` and tail p < 0.05;
- `O − E > 0` on at least 2 of the 3 primary days;
- partner `O/E` > third-whale `O3/E3`.

**Fail** (retire A for this endpoint): `O ≤ E`, or partner `O/E` ≤ third-whale `O3/E3` while both exceed 1. The second case supports B.

**Inconclusive:** fewer than 15 eligible partner episodes, or anything else.

Also report:

- **Caller already moving.** Whether the caller C was stroking in the 10 s before the cue, using the link offset to place the cue on C's clock. Report onsets separately for calls from a still caller and from a moving caller.
- **Dominant day.** The result without the day contributing the most episodes.
- **Each onset.** Listener, day, row locator, delay and whether the caller was stroking.
- **Sensitivity.** 29 Apr 2014 added; horizons of 15 s and 60 s. The 30 s horizon is the primary.

## What this cannot show

A positive result would mean the partner's call predicts the listener's next strokes better than nearby times do. It would not show that the listener heard, understood or obeyed the call. A shared cue not recorded on the tags remains possible: for example, the movement of a third whale. Missing annotation is not silence, so third-whale cues and baseline times may contain unannotated calls.
