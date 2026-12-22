# How many short pauses does the calling order force?

[T-1268](shared-pause.md) follow-up · @d0kukin with OpenAI Codex ·
[#1340](https://github.com/DenisSergeevitch/whales2human/pull/1340) · 22 December 2026
· [Plan before scoring](https://github.com/d0kukin/whales2human/blob/c3e1028c713163829801fa80d5ae7a2ce5f1b817/experiments/pause-floor-plan.md)
· [Replay](../../experiments/README.md#how-many-short-pauses-are-forced)

**Of 415 changes of label, 259 followed a pause under 2.5 seconds.
At least 197 must do so if we keep the calling order and each label's own
rhythm.** Guess “change” below 2.5 s and “repeat” otherwise. Even the
worst placement of those rhythms beats guessing “repeat” by 104 calls.

| Guess at a marked start | Correct changes / 415 | Correct repeats / 634 | Correct / 1,049 |
| --- | ---: | ---: | ---: |
| Always repeat | 0 | 634 | 634 |
| 2.5 s rule as recorded | 259 | 541 | 800 |
| 2.5 s rule at its minimum | 197 | 541 | 738 |

[T-1268](shared-pause.md) suggested the cut after scoring. We check this
binary rule on all its eligible starts. Its regression on a narrower
range stands unchanged. The bound takes the label sequence as given, including the answer.
It cannot establish that one whale responded to another.

## Two examples

When B fits between two calls by A, moving B later lengthens one pause
and shortens the next by the same amount. Both pauses must stay nonnegative.
Each pause ends at the indicated [S19A](../../SOURCES.md#s19a-retagged-deployment)
line's start, counting the header as line 1.

- On 2 March 2015 the pauses at **1010 and 1011** add to **1.3781503 s**.
  Both must be short.
- On 16 April 2014 the pauses at **3232 and 3233** add to **3.7333727 s**.
  Either can reach 2.5 s, but they cannot both do so. Only the first is
  short as recorded. Sliding B can swap which guess is right.

## Proof of the minimum

Within each run shift all calls of each label by one offset. Preserve
durations, non-overlap and at most 10 s between starts. Keep run membership
fixed. Offsets are independent across runs, with no absolute time anchors.

A pause from A to B changes by B's offset minus A's. Offsets cancel in
any sum where each label occurs equally often on both sides.

1. **At least 197.** Sums under 2.5 s force 141 individual switches short.
   Among the rest, 56 disjoint pairs each have less than 5 s available
   for both pauses. At least one in each pair stays short. In 55 pairs
   the directions are opposites. For the last pair, lines 464 and 465,
   all four pauses at lines 462–465 together total only 2.6462 s.
   The proof counts each scored switch at most once and needs no 10 s cap.
2. **Exactly 197 is possible.** Each gap bounds the difference of two
   offsets in both directions. Adding constraints along paths gives the
   tightest bounds. The [script](../../experiments/pause_floor.py) tries
   making each switch long first, backtracks when needed and checks a
   placement attaining the bound in every run.

All 93 short repeats stay short. That guarantees **197 − 93 = 104**
extra correct guesses. The other 62 of the observed 166 can disappear.
The calculation assigns no cause to those 62.

## What can change the answer?

- **Later calls.** Each four-call window alone forces 93 individual
  switches short. Using the run through each target start raises this to
  115. The other 26 of 141 need later calls. The middle count and the
  boundary check below were [added after scoring](../../experiments/pause-floor-plan.md).
- **Exact ties.** The first construction put 79 scored gaps at 2.5 s
  and 50 at zero. All 291 runs still attain the minimum with a 1 ms
  gap or more at every label change and at least 1 ms between every
  scored switch and the cutoff. Field clock precision remains unknown.
- **Dates.** At the minimum the rule wins on 10 of 14 dates, ties on
  12 May 2016 (no switches) and loses on 29 April 2014, 19 March 2015
  and 12 April 2016. On 19 March, 16 short switches against 14 short
  repeats can fall to 11 against 14. The pause at line 1306 can move
  from 0.628 to 2.662 s. Omitting one date leaves +67 to +107, with
  +67 after dropping the largest day, 2 March 2015 (347 starts).
  Choosing one scoring tag per date gives +73 to +97 over all choices.

## Scope

The Dominica Sperm Whale Project recorded the calls.
[Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment)
retagged them. Of 3,933 marks, 157 lack a role or focal flag, 59 fail the
release cut and 36 tie within 10 ms. Overlap or a start spacing above
10 s breaks a run. Short runs exclude 1,759 marks. In 291 longer runs
the first three supply 873 history marks. Breaking at omitted rows
changes no target. The 1,049 scored starts span 148 excerpts on 21 of
23 tags. All [14 dates](../../tools/encounters.csv) were used before.

Recorders can share events, labels can be wrong and gaps can hide clicks.
Shared activity or replies may already have shaped the order and rhythm.
To test a listener, use new, continuous recordings with independently
identified callers. Before the next start, compare the listener's own
timing and shared activity with and without the other call. Include
intervals with no return when coverage permits.
