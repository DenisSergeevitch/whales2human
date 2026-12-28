# Plan · Does an overlapping change of voice forecast the next one?

Owner: contributor of this fork (GitHub handle recorded in the PR) with Claude Code (Opus 5.5).
Branch `exchange-overlap-carry`. Written 2026-12-26 **before any scoring code was run**.
Lane: Stage 2 Pattern, the form of an exchange between two whales.

## Question

Inside an exchange, the voice changes many times: whale A calls, then whale B
comes in. Sometimes B starts while A's coda is still going (an **overlap**),
sometimes after it has ended. **When the previous change of voice overlapped,
is this change of voice more likely to overlap too, beyond what each whale's own
calling rhythm already predicts?**

If two whales simply call on two independent clocks, whether B lands inside A's
coda is set by B's own phase and A's coda length. A carry-over beyond those two
clocks and beyond the recording's overall overlap habit would be a property of
the exchange itself (a mode of "calling over" versus "taking turns").

Expected direction: positive (overlap follows overlap). The frozen model carries
whatever sign it learns on the development dates; the test only asks whether the
cue improves held-out forecasts.

## Stage and check

Stage 2 · Pattern is at level 3 (found, held, transferred) through W01. The only
check left is **settled** for that stage, and this study cannot pass it: it is a
new exchange-form pattern, not a rival test of W01. The most this study can show
is **found + held** for a new Stage-2 pattern: the rule below, frozen on S01
development dates, improving held-out forecasts on S04 May 2018 by the pass
criterion. **The progress bar does not move under any outcome of this study.**
A failure is recorded in `theories/failed/`.

## Data

- **Development (fit only):** [S01](../../SOURCES.md#s01-dominica-dialogues)
  `sperm-whale-dialogues.csv` (SHA-256 `1856c8bf…`), the seven development dates
  of [the launch rules](../README.md#which-recordings-count): 2014-04-16,
  2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31. Date from
  the tag day number in `REC` (`sw106`, `sw114`, `sw119` = 2014; `sw061`, `sw078`,
  `sw085`, `sw090` = 2015).
- **Primary held-out test:** [S04](../../SOURCES.md#s04-may-recordings) May 2018
  worksheets, 20 May (`sw140a`, `sw140b`) and 23 May (`sw143a`). Use the 27 launch
  sheets ([inputs.sha256](../inputs.sha256)) minus the eight with empty `Focal`
  (sw140b 7, 8, 28, 30, 31, 33, 36, 38) and minus source-uncertain sw140b 27 and
  sw143a 8, exactly as #33 and T-343 do: **17 clips** (sw140a 2, 3, 15, 16;
  sw140b 11, 12, 13, 14, 25; sw143a 1–7, 9). The overlapping views sw140b 19, 21,
  26 are not in the launch list, and #749 found no other time overlap among the
  sw140 clips, so no event is seen twice. Read `Sheet1` only; strip whitespace of
  header cells.
- **Secondary (spent, exploratory only):** S01 six later dates 2015-04-01,
  2015-04-07, 2015-04-10, 2016-04-24, 2016-05-12, 2016-05-13 (tags `sw091`,
  `sw097`, `sw100`, `sw115`, `sw133`, `sw134`). These were scored by many earlier
  studies; no setting is chosen on them.
- The script verifies every input checksum against `experiments/inputs.sha256`
  and stops on a mismatch.

**Already examined by me:** the first five rows of `sw140a_Coda_2.xls` (to read
the column layout; one focal/non-focal overlap is visible there). No overlap
statistic of any table was computed before this plan. Others have used S04 and
S01 overlaps for other outcomes: T-3008 (previous overlap → quick return,
including May), T-3022, T-1806, T-416, T-435.

## Closest work (searched open PRs for exchange, overlap, alternation, second voice, reply, ends)

- Open #3282 (T-3282): a quick second voice does not foretell a longer exchange
  (27 reused exchanges). Outcome there is exchange length; here it is the overlap
  of the next change of voice.
- Open #1281: who ends an exchange (retired). Different outcome.
- Open #1534: does the second voice react to short/long/overdue intervals. Cue is
  interval surprise, outcome is timing of B, not overlap carry-over.
- Merged T-3008 ([restart-clock](../../theories/failed/restart-clock.md)): a
  previous overlap does not forecast the next quick return (incl. May). Same cue
  family, different outcome (return within seconds after a coda ends, not
  overlap of the next entry).
- Merged T-3022 ([within-wearer](../../theories/current/within-wearer.md)),
  T-1806 ([after-overlap](../../theories/current/after-overlap.md)), T-2375
  ([route-vote](../../theories/failed/route-vote.md)), T-737 and
  [paired starts](../../discoveries/paired-starts.md) (not repeated here).
- Sister claim in this run: `exchange-entry-length` (entry gap → exchange length).

## Units and definitions (the whole method)

**Codas.** S01: one row = one coda; start `s = TsTo`; click times
`s + cumsum(ICI1..ICI(nClicks−1))`; end `e` = last click time. Voice = `Whale`
label, local to its `REC`. Recording unit = `REC`. S04: one row = one coda; click
times = the non-empty `ToA` cells (columns 5 onward); `s` = first, `e` = last;
voice = `Focal` (1 = tag wearer, 0 = any other whale; the non-focal class may pool
several whales). Recording unit = clip (worksheet). Rows are sorted by `s` within
the recording unit (S04 rows are not in time order). Rows with fewer than 2 clicks
or an empty voice are dropped and counted.

**Exchange.** Within a recording unit, walk codas in start order and keep the
running latest end `E`. A new exchange starts at a coda whose start is more than
**10.0 s** after `E`.

**Change of voice (event).** Consecutive codas `k−1` (voice A, start `a0`, end
`a1`) and `k` (voice B ≠ A, start `b0`) in the same exchange with
`a0 < b0` and `b0 − a1 ≤ 3.0 s`. **Outcome** `Y = 1` if `b0 < a1` (B starts
before A's last click), else 0.

**Shared-click screen.** Drop the event if any click of coda `k−1` and any click
of coda `k` are within **1 ms** (one click entered for both whales, T-2524/T-319).
Screened events still count as previous changes? **No**: a screened event is
removed everywhere (it is neither scored nor used as a cue).

**Cue.** `X` = `Y` of the previous kept event in the same exchange (the latest kept
event whose coda `k` started before `a0`, or equal to coda `k−1`). Events without
a previous kept event in the exchange abstain (counted).

**Prediction time** = `a0`, the start of the outgoing coda. The cue is resolved by
`a0` (see the timing note below). The forecast is conditional on a change of voice
happening (it asks how B comes in, given that B comes in next).

**Rival features (all known at `a0`):**

1. `m` = two-clocks margin = `(bL + IB) − (a0 + DA)` in seconds, clipped to
   [−5, 5]. `bL` = start of B's latest coda that started before `a0` in the same
   exchange; `IB` = start-to-start interval between B's last two codas started
   before `a0` in the same exchange; `DA` = duration (`e − s`) of A's latest coda
   that **started before `a0`** in the same exchange. Requires B ≥ 2 and A ≥ 1
   earlier codas in the exchange; otherwise the event abstains (counted).
2. `m < 0` indicator (the two clocks alone predict an overlap).
3. `log(DA)` (duration floored at 0.01 s).
4. `log(DB)`, duration of B's latest earlier coda (floored at 0.01 s).
5. `log(1 + n30)`, codas of any voice started in `[a0 − 30 s, a0)` in the unit.
6. Running overlap rate of the recording: `(k + 0.5)/(n + 1)` over the kept
   events of the same recording unit whose coda `k` started before the start of
   the cue event's coda `k` (so the cue event itself is excluded).
7. `log(1 + n)` of that running count.

**Models.** Rival R = intercept + features 1–7. Full F = R + `X`. Features are
standardised with development means and SDs. L2-penalised logistic regression,
penalty λ = 1.0 on all slopes (not the intercept), fitted by Newton iterations on
the development events only. No setting is tuned.

**Score.** Mean log-loss gain per event in nats, `gain = mean(LL_F) − mean(LL_R)`
of the held-out log-likelihood (positive = the cue helps). Event-weighted.

## Pass / fail (primary, S04)

- **Gate:** at least 40 scored S04 events with at least 10 overlaps and 10
  non-overlaps. Otherwise "insufficient".
- **Held (pass)** requires all of:
  1. `gain > 0`;
  2. 95% clip-bootstrap interval (2,000 resamples of the clips with events,
     seed 20261226) entirely above 0;
  3. gain > 0 on each of the two May dates separately;
  4. within-recording shuffle: permute `X` among the scored events of the same
     clip, 2,000 times, scoring the frozen F; the observed gain must exceed at
     least 95% of shuffled gains (one-sided p ≤ 0.05, counted as
     `(1 + #shuffled ≥ observed)/(1 + 2000)`).
- **Fail** if the gain is ≤ 0 or the interval excludes 0 from above.
- Anything else is **undecided**.

**Secondary (exploratory):** the same scoring on S01 later dates with a date
bootstrap. **Declared sensitivities** (reported, do not decide): (a) without the
shared-click screen; (b) entry window 1.5 s instead of 3.0 s; (c) S04 only events
where B is the non-focal voice and only where B is the focal voice.

## Strongest competing explanation

**Recording-level overlap habit**: some excerpts have many overlaps (whales close
together, crowded calling, an annotator who splits overlapping clicks), so any
earlier overlap predicts a later one without any turn-by-turn carry-over. The
running-rate features (6, 7) and the within-clip shuffle address it. Second rival:
**two independent clocks** drifting slowly in phase, which makes consecutive
outcomes alike; features 1–2 address it. What the design cannot exclude: errors
in caller assignment (S04's non-focal class pools whales; S01 labels are
retrospective), echoes or split codas (T-2524), and annotation coverage gaps
(a missed coda changes which pair counts as consecutive).

## Checks before scoring (reported on the result page)

- rows listed by two tags (S01 dev only; S04 views do not overlap);
- no table join with clock offsets is made (each recording unit is self-contained);
- counts of overlaps and non-overlaps on the held-out dates (enough to test?);
- an independent recount with separately written code of the S04 events,
  outcomes, cue and the verdict.

---

**Note added 26 December 2026, after the result and a review.** The text above is
unchanged. Four things to know when reading it:

- The "timing note below" was never written, and "all known at `a0`" is wrong. In
  264 of 1,020 development, 34 of 147 May and 21 of 207 later cases the cue rests
  on a click after `a0`. Counts and refits: `timing_split.py`, and the
  [result page](../../theories/failed/overlap-carry.md#the-cue-was-not-always-known-in-time).
- The closest merged study is missing from the list:
  [T-569](../../theories/failed/reciprocal.md) asked nearly the same question on
  S01. T-2996 is missing too. T-2375 concerns a whale's body turn and does not
  belong there.
- The "sister claim in this run" is
  [#3282](https://github.com/DenisSergeevitch/whales2human/pull/3282).
- The rule and the verdict stand as frozen.

**Second note, 26 December 2026, after a second review.** The data section misses
that nine codas of sw140a clips 15 (rows 3 to 5) and 16 (rows 13 to 18) are also
credited to the wearer of sw140b, on views outside the launch list
([T-493](../../theories/current/may-join.md),
[T-1806](../after-overlap/check-notes-output.txt)). The
[repository rule](../README.md#which-recordings-count) asks to leave out such
credits, and this plan did not. The frozen rule gives FAILED (−0.0021). Without
the one change that uses a disputed coda it still reads failed (−0.0004 on 146
changes). Without both clips it would read undecided (+0.0043 on 141 changes).
Post hoc: `disputed_credits.py`.
