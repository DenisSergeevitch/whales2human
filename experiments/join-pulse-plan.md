# Can a later pulse of the caller's click create a one-second join?

@Waland2 with OpenAI Codex · exploratory follow-up to
[T02](../theories/current/shared-rhythm.md),
[#548](https://github.com/DenisSergeevitch/whales2human/pull/548) and
[#914](https://github.com/DenisSergeevitch/whales2human/pull/914).

## Before scoring

I know #548's positive but fragile result and #914's stereo counts.
In particular, two apparent entries (S19A lines 42→43 and 140→141)
land 3.10 and 9.42 ms after wearer clicks, with wearer-like direction.
A click can contain several pulses. Even if the two *calls* come from
different whales, the joiner's first *mark* could belong to the caller.
I read those reports, the #548 method, the [own-clock failure](../theories/failed/recipient-clock.md),
the [role warning](../theories/failed/role-one.md), [crop warning](../theories/failed/window-timing.md),
the S19A header, tag, focal and role counts and clip ordering. No timing
scores, waveform measurements or new counts of joins seen. This tests
a specific rival on reused recordings. No independent replication.

## Fixed prediction and comparison

At time t, just before another local voice B returns, double its relative
start rate if a tagged whale A began a coda in [t − 1 s, t), strictly
after B last finished. Otherwise keep it unchanged. Condition on observed
returns, never infer silence from missing marks. Ask whether the cue
improves prediction even if a first mark near A can be reassigned.
Another rival is two voices following their own schedules in a busy bout.

- [S19A](../SOURCES.md#s19a-retagged-deployment) pinned CSV. A = Focal 1,
  B = Focal 0 within Tag, REC and Whale. No identity from synchrony.
  Use the [seven development dates](README.md#which-recordings-count),
  tags 106a 114b 119b 061b 078a 085a 090b. Separate, frozen sensitivity
  on six spent dates 091b 097a 100b 115b 133a 134a (133b lacks flags)
  and extra 103a. No fit. Never tune on the later panel.
- Sum positive intervals, round times to nanoseconds. Mark incomplete
  calls, missing roles and cross-tag matches on the same day (equal counts,
  all gaps within 2 ms and at least one focal credit) as unsafe. Use
  alternate tags only for that screen. Split each REC at gaps over 30 s
  between successive starts. Use consecutive B rows within a block,
  no skipping. Require a complete previous B, a positive pause, first
  **and second** marks of a complete next B within 30 s of the previous
  end, and no unsafe call intersecting the previous start through B2.
  This fixed panel conditions on annotation and follow-up. It cannot
  forecast whether a call will ever be marked.
- For each observed pause d, compare all such intervals of that same B
  in that block still at risk at d (pause ≥ d, including itself).
  Query each at its own origin + d. Under equal rates, the expected cue
  is the fraction p cued there. Score log gain in nats
  `cue * log(2) − log(1 + p)`. Ties share the risk set. Keep zero gains
  including singletons. Report sum of cues vs sum of p, changed forecasts,
  misses, conditional loss and gain per return, then average dates equally.
- If B1 is within ±15 ms of **any** A click, allow either B1 or B2 as
  start. Exhaust all choices jointly per block and local B, rebuilding
  every affected risk set. Sum the minimum gains, also report maxima.
  If over 16 ambiguous intervals in any group, bound its score term by
  term with worst and best possible cued fractions. Do not change other
  marks, histories, block membership or eligibility. This challenges
  single misplaced onsets, not whole-call attribution, longer echoes or
  hidden calls. Also report ±30 ms and moving only the two named starts.
- Check 999 independent uniform circular shifts of A starts by block
  (first start through last marked end, seed 548914) with B unchanged.
  Also check 0.2–1 s leads, a future A onset within one second as a
  noncausal diagnostic, and stratifying further by whether another B
  start occurred in the 10 s before its previous call and whether any
  A started in those 10 s. No lookahead in the cue itself. A arrival on
  its own tag precedes possible receipt elsewhere only approximately.
  None of these clocks establishes that B heard A or had not prepared
  its call.
- Require ≥5 development dates with varying risk-set cues and ≥40
  changed forecasts overall, else inconclusive. Retire the fixed doubling
  rule if date-mean gain <0.005 nats (less than half #548's reported
  per-voice improvement). To call it robust require ≥0.005 even at
  the 15 ms minimum, positive on every date omission at that minimum,
  and nominal gain strictly above 95% of shifts. Otherwise leave
  robustness open. Report a 95% percentile range from 10,000 date
  resamples and all omissions. Check the later panel once with the
  unchanged method, reporting absent dates. No listener claim.

## Check the two suspected examples independently of the forecast

Use [S07](../SOURCES.md#s07-wham-clips) version a2e5d6dd. Verify
the #748/#914 inferred sequence and duration joins of 1225/1253 and
1339/1351 and seek identical PCM in the overlap. No duplicate trials.
Compare B1 with A's *other* clicks at the same delay and B's later
clicks. Use 2–45 kHz stereo audio, 1 ms snippets, peak within ±0.5 ms
of the mark and normalized waveform correlation allowing ±0.2 ms lag.
Report inter-channel delay relative to both trains. Test separability
on withheld A pulses alone and with a measured later B click added
at its recorded amplitude. A match to A alone cannot exclude a quieter
B. Abstain on an unresolved direction, unverified join, or poor
recovery. Show where B2 lands even if the first mark is rejected.
No waveform decision selects the forecast panel.

Run `python -I experiments/join_pulse.py "$D" --cases` with the
pinned retag.csv and `python -I experiments/join_audio.py "$D"` with
the four WAVs in S07. Include all exclusions, per-line misses and a
separate calculation from source to verify counts and extreme scores.
Record changes and failed checks before any further scoring.
