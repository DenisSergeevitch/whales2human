# Frozen plan: does one whale's coda predict another whale's next coda?

Status: **exploratory**. The S01 dialogue table was inspected while this plan was
being written, and every Dominica date in S01 was already used by the launch
analyses (see `experiments/README.md#which-recordings-count`). No untouched
encounter exists in S01, so this cannot be a confirmatory test. It is a
controlled negative result on reused, fully identified data.

Owner: @neurogen-dev (the contributor's GitHub account). Track: new question,
adjacent to T02. Branch: `research/turn-prediction-s01`.

## The two explanations with different predictions

A single recording file can carry two or more local role labels ("Whale 1",
"Whale 2", ...) whose codas interleave in time. Two readings predict different
outcomes for the **next** coda of the second whale after the first whale calls:

1. **Specific cue (signal -> response).** The acoustic form of the *immediately
   preceding* coda carries information about the partner's next coda: how soon it
   arrives (timing) and what form it takes (duration). A shorter/longer response
   or a matched form should follow the specific call more closely than it follows
   any other call in the session.
2. **Shared context (rhythm + local repertoire).** The exchange runs on a shared
   local clock and a shared local coda type. The partner's next coda is
   predictable, but from *any* call in the same local window, not from the
   specific preceding call. Temporal adjacency adds nothing once the local state
   is known.

These differ in one decisive way: **does being the immediately preceding call
matter, or would an equally recent but non-adjacent call predict just as well?**

## Scope and unit

- Data: S01 `sperm-whale-dialogues.csv` (Sharma et al. 2024), all 48 recording
  files, no date filtering (exploratory).
- Unit of comparison: one **turn opportunity** = a coda of role A that begins
  after the previous coda of role B and before B's next coda, i.e. B answers A.
  A file contributes a turn only if its two most frequent roles each have at
  least 15 codas. Both directions (A predicts B and B predicts A) are scored.
- Caller: role A. Recipient: role B. Behaviour: the onset time and duration of
  B's next coda. Horizon: within an ongoing exchange, `L <= 15 s`.
- Abstain when there is no intervening A coda, when fewer than 15 codas exist in
  either role, or when the next B coda is more than 15 s after the A coda (the
  exchange has lapsed). Missing annotations are not evidence of silence.

## Scores and comparison

- **Timing test.** Response lag `L = onset(B_next) - onset(A)`. Does A's content
  (duration; terminal-gap / median-gap ratio; click count) predict `L` after
  controlling B's own previous inter-coda gap? Score: partial correlation.
  Predicted direction under explanation 1: a clearly positive partial
  correlation. Under explanation 2: indistinguishable from zero.
- **Form test.** Does A's coda duration predict B's next coda duration after
  controlling B's own previous duration? Then ask whether the immediately
  preceding coda is special:
  - decay curve of the partial correlation against the temporal distance between
    the chosen A coda and B's next onset (bins 0-2, 2-5, 5-10, 10-20, 20-40,
    40-80, 80+ s);
  - adjacency effect = partial correlation using the immediate A coda minus the
    partial correlation using an A coda 10-40 s away, with a 95% CI from a
    bootstrap that resamples whole encounters (files sharing the first five
    characters are one encounter; this collapses the a/b tag duplicate views).
- **Positive control.** B's own previous duration must predict B's next duration;
  if that correlation is absent the pipeline is broken, not the hypothesis.

## What would disprove the specific-cue reading

A clearly positive content->timing partial correlation, or an adjacency effect
whose bootstrap 95% CI excludes zero and a decay curve that falls sharply away
from `L`. If the immediate call is not measurably better than a call tens of
seconds away, the specific-cue reading fails for these data.

## Known limits stated in advance

- Role labels are local to a deployment and can pool animals or split one animal
  across tracks; a "turn" is not a proven exchange between two identified whales.
- Multiple tags (a/b) can record the same encounter; the bootstrap collapses
  these, but the point estimates pool them.
- A negative here rules out a strong content-specific predictive signal in this
  annotation table. It does not show whales never signal, and it says nothing
  about physical movement (that is T01, which needs tag depth and posture).
