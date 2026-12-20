# F05 · Does a whale's coda forecast the partner's next coda beyond the shared session?

**Answer from this test: no, not through the acoustic content of the specific
call.** In the S01 Dominica dialogue table, a second whale's next coda is
predictable — but from any recent call by the first whale, not from the
*immediately preceding* one. The coupling is a shared local clock and a shared
local coda type, not a specific signal that carries information about the
partner's next move. This is a controlled negative on the strong reading of the
central question, on reused data (exploratory; see [limits](#limits)).

## The question and two explanations

A recording file can hold two or more local role labels whose codas interleave.
After "Whale A" calls, what can we say about "Whale B"'s next coda?

1. **Specific cue (signal → response).** The form of the *immediately preceding*
   coda tells us how soon B answers and what B produces. The specific call should
   predict better than an equally recent call that is not the trigger.
2. **Shared context (rhythm + local repertoire).** The exchange runs on a shared
   local clock and a shared local coda type. B's next coda is predictable, but
   from *any* call in the same local window; adjacency adds nothing.

They make different predictions about one quantity: **does being the immediately
preceding call matter?**

## Data, unit, and frozen rule

- [S01 sperm-whale-dialogues.csv](../../SOURCES.md#s01-dominica-dialogues),
  3,840 codas in 48 files. Every Dominica date here was already scored by the
  launch analyses ([date rules](../../experiments/README.md#which-recordings-count)),
  so nothing is an unseen encounter. The plan was frozen in
  [plan-turn-prediction.md](../../experiments/plan-turn-prediction.md) before the
  final run.
- **Unit:** a *turn opportunity* — a coda of role A that begins after B's
  previous coda and before B's next coda. A file qualifies when its two most
  frequent roles each have at least 15 codas; both directions are scored. We
  keep ongoing exchanges only: the answer arrives within `L ≤ 15 s`. Result:
  **1,495 turn opportunities in 36 files, 13 encounter groups.**
- **Caller** role A, **recipient** role B, **behaviour** the onset time and
  duration of B's next coda. Information used: A's coda and B's own previous
  coda. Nothing after B's next onset is used.
- **Abstain** with no intervening A coda, a role under 15 codas, or `L > 15 s`.
  Missing annotation is never read as silence.

## Result 1 — timing: the content does not set the answer delay

Response lag `L = onset(B_next) − onset(A)`, median **1.65 s**. After controlling
B's own previous inter-coda gap, the partial correlation of `L` with each A
feature is near zero at every horizon:

| A feature | L ≤ 8 s (n=1463) | L ≤ 10 s (n=1480) | L ≤ 15 s (n=1495) | L ≤ 20 s |
| --- | ---: | ---: | ---: | ---: |
| A duration | +0.020 | +0.024 | +0.034 | +0.034 |
| A terminal-gap / median ratio | +0.014 | +0.020 | +0.015 | +0.015 |
| A click count | +0.033 | +0.036 | +0.030 | +0.030 |

A whale's call does not say "answer in 1 s" versus "answer in 4 s" through how
long it is or how it ends.

## Result 2 — form: the partner's next duration tracks *any* recent coda

B's next duration is correlated with the immediately preceding A duration at
partial **+0.397** (controlling B's own previous duration, n=1495). On its own
that looks like copying. But the positive control shows B's own previous
duration predicts B's next duration at **+0.678**, so the pipeline detects real
structure. The decisive test is whether the *immediate* call is special. It is
not:

| Temporal distance, A coda to B's next onset | partial corr(B_next_dur, A_dur \| B_prev_dur) |
| --- | ---: |
| 0–2 s (the intervening call) | +0.403 |
| 2–5 s | +0.461 |
| 5–10 s | +0.375 |
| 10–20 s | +0.375 |
| 20–40 s | +0.408 |
| 40–80 s | +0.356 |
| 80 s + | +0.184 |

The curve is flat out to about a minute. An A coda **10–40 s away** predicts
B's next duration at +0.414, indistinguishable from the immediately preceding
call at +0.396. A distribution-free check agrees: the Spearman rank correlation
is +0.770 for the immediate call and +0.718 for a call 10–40 s away, so the
negative does not depend on linearity or outliers. Across a bootstrap that
resamples whole encounters (1,000 draws, seed 20261220, a/b tag duplicate views
collapsed), the adjacency effect (immediate − far) is **−0.000, 95% CI
[−0.106, +0.106]**, with 55% of draws at or below zero. Leave-one-encounter-out
keeps the raw partial correlation in **+0.374 … +0.421**, and in every one of
the 13 encounter groups the immediate and far estimates are close. The
correlation between consecutive turns is local coda-type persistence, not a
response to the specific call.

## Result 3 — the rhythm is real: a shared clock, not independent calling

A positive control confirms the coupling is genuine. For every ongoing B turn
(two consecutive B codas 0–15 s apart, 2,727 turns), ask whether an A coda falls
in the gap. Compare the observed fraction with a null that circularly shifts A's
whole train by a random offset within the file, preserving each whale's rate but
destroying the phase relation.

| Ongoing B turns | With an intervening A coda | Circular-shift null |
| ---: | ---: | ---: |
| 2,727 | **0.508** | 0.146 ± 0.020 |

The two trains interleave in about half of turns, more than three times the
chance level for the same call rates. So the rhythm is a real shared clock; the
negative above is not a power failure — the same data show strong interleaving
while showing no content-specific effect.

## Result 3 — the shared rhythm is real, so the negative is not a power failure

Before accepting "shared state," it is fair to ask whether the two trains even
interact. They do. For every ongoing B turn (two consecutive B codas 0–15 s
apart, 2,727 turns), an A coda falls inside the gap in **50.8%** of cases. Under
a circular-shift null that keeps each whale's rate but destroys the phase
relationship, the same measure is **14.6% ± 2.0%** (500 draws). The two trains
interleave far more than chance: a real shared clock and turn-taking structure.
So the negative is specific — content carries nothing *on top of* that clock —
not an absence of coupling.

## What this means for the central question

Two whales' coda trains are genuinely interleaved (Result 3), on a tight local
rhythm (turn gap median 4.5 s, answer lag median 1.65 s). But the *acoustic
content* of one whale's coda carries no extra information about the other's next
coda: not its timing (Result 1), and not its form once the local coda-type state
is known (Result 2). The content-free rhythm predicts *that* the partner is in
an active exchange; it does not predict the partner's next move better than the
shared local state already does. For this annotation table, "signal → specific
response" is not supported; a shared schedule and shared repertoire are. This
matches the published turn-taking observations ([Schulz et al. 2008](../../SOURCES.md#s13-schulz-2008-sperm-whale-coda-interactions): whales
respond within 2 s, often overlapping/matching) and the Sharma et al. 2024 note
that coda duration varies smoothly within an exchange — our flat decay curve is
exactly that smooth drift.

## Interdisciplinary context (interpretation only, no new data)

The same pattern is what several fields would expect when coupling is shared
state rather than a transmitted message. None of this is new evidence; it only
frames the test above.

- **Conversation analysis / ethology.** Turn-taking is studied as a timing
  structure first: who may speak, and after what gap. Human and primate
  turn-taking are described by the *distribution* of inter-turn gaps and by
  overlap rules, independent of message content. Here the exchange shows a
  stable local rhythm with no content-specific effect on the gap, i.e. a timing
  scaffold without a demonstrated content channel.
- **Synchronization / entrainment theory.** Two coupled oscillators, or two
  animals on a shared environmental cue, produce alternation and correlated
  forms without either driving the other. That predicts exactly what we see: a
  flat "how far away is the other call" curve. A true event-triggered response
  would instead show a sharp drop as the cue recedes.
- **Information theory.** The question "beyond prior behaviour and shared
  situation" is a conditional mutual-information question,
  `I(B_next ; A_coda | B_past, local state)`. The partial correlations here are a
  linear proxy; they sit near zero, so there is no measurable transfer from the
  specific call once the local state is known.
- **Complexity / shared latent state.** The decaying-but-slow correlation out to
  ~1 min is the signature of a latent "local coda type / activity mode" that both
  whales share and that drifts, not of a per-call code.

The strongest remaining puzzle piece this does **not** address is the physical
one: whether a call changes a *listener's movement*. That needs depth and
posture, and it is the open [T01](../current/dive-intention.md) test.

## Limits

- **Exploratory, not confirmation.** All dates were already used; the table was
  inspected while planning. This is a controlled negative/robustness result on
  reused data, not a pre-registered test on unseen encounters.
- **Role labels are local.** "Whale 1/2" can pool animals or split one animal
  across tracks; a "turn" is not a proven exchange between two identified whales.
  A recorder hearing a sound does not show a particular whale heard it. The
  negative holds under that uncertainty but does not prove whales never signal.
- **Duplicate tags.** Five file pairs are the same encounter on two tags
  (sw090a/b 002/004/005, sw091 a003/b002, sw119 a/b 001); the bootstrap collapses
  them, the point estimates pool them.
- **Underpowered at encounter level.** Only 13 encounter groups, so the
  encounter-bootstrap CI is wide (±0.11). The flat decay curve and the
  consistently near-zero adjacency effect, not the CI alone, carry the argument.
- **Vocal move only.** This says nothing about physical movement. The listener
  question (T01, dive initiation) still needs tag depth and posture.

## Next decisive test

Get independent encounters with a role assignment that does not rely on the
timing match being tested (direction, waveform, or tags), and repeat the
adjacency contrast. A content-specific effect would show up as an immediate-call
partial correlation clearly above the 10–40 s control. On the behaviour side,
the open [T01 dive-intention test](../current/dive-intention.md) remains the
priority, because there a recipient's movement can be measured directly.

### Continuation directions from the literature and repo

- **Within this question (content channel).** The negative is on *duration*.
  S01 also codes rhythm (ICI pattern) and tempo; test whether *rhythm class*
  (not duration) of the immediate coda predicts the partner's next *rhythm
  class* above the same 10–40 s control. This is the open part of T02.
- **Behaviour channel (T01).** The open gap is movement: use S06 depth/posture
  to test whether any coda feature predicts a listener's *next dive*, with the
  listener's prior movement as the baseline — [PR #1](https://github.com/DenisSergeevitch/whales2human/pull/1)
  is the first attempt and a negative.
- **Causality, not correlation.** Transfer entropy / variable-lag Granger
  (information-theoretic, handles non-linear and lag-varying coupling) on the
  interleaved click trains is the natural next statistic; it asks whether one
  train improves prediction of the other beyond its own history, which is the
  formal version of the question this page answers negatively for content.
- **Independent data.** S02 (Pacific), S03 (Galápagos), S05 (birth encounter)
  and S06/S07/S08 archives are in the ledger; a pre-registered adjacency
  contrast on one of them, with role assignment independent of timing, would
  turn this exploratory negative into a testable claim.
- **External check.** [Schulz et al. 2008](../../SOURCES.md#s13-schulz-2008-sperm-whale-coda-interactions) reported response within 2 s and
  matching/overlap — consistent with our 1.65 s median lag and shared rhythm;
  a replication on their sample with the adjacency control would discriminate
  content-matching from shared drift.

## Related work (same repository, different samples/controls)

This independent adjacency control is consistent with several concurrent
contributions on the same launch data; none is a replication on new encounters.

- **PR #1** (@vezmenov, T01): a fast opening from another source did not improve
  a shallow listener's 20 s depth forecast. The movement-side analogue of this
  negative.
- **PR #12** (@kotlyarovsa, T-12): a time-reversed mirror test of whether the tag
  wearer follows a coda it just heard; gain came from one exchange and vanished
  within a coda type — inconclusive, no robust following. Cites this PR as the
  adjacency control.
- **PR #5, #6, #8, #9** (@vezmenov, @aumkara, @Tmit1, @hey-dmitri, T02): other
  voices' opening pace / tempo did not beat the wearer's own recent history in
  next-opening forecasts.
- **PR #10, #11, #13**: nearby recipient-entry / overlap / orientation tests.

Taken together these converge on the same picture: **timing coupling is real,
but specific acoustic content adds little to predicting a partner's next move.**
The next discriminating test needs independent encounters with role assignment
that does not rely on the timing being tested.

## Reproduce

```sh
D="$HOME/whales2human-inputs"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/turn_prediction.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
```

Expect 1,495 turn opportunities in 36 files / 13 encounter groups, timing partial
correlations ≤ 0.04, the flat decay table above, raw form partial +0.397 with
positive control +0.678, rank check +0.770 (immediate) vs +0.718 (10–40 s),
adjacency effect −0.000 with 95% CI [−0.106, +0.106], and rhythm coupling
0.508 vs 0.146 ± 0.020 (2,727 ongoing turns). The script checks the S01
SHA-256 before reading and stores no data.

[S01 credit](../../SOURCES.md#s01-dominica-dialogues) · [Plan](../../experiments/plan-turn-prediction.md) ·
[Log](../../LOG.md) · [Failed-theory index](README.md) · [Rules](../../AGENTS.md)
