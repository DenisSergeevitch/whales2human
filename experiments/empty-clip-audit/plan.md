# Plan: recheck the clips that all three searches flag

28 December 2026 · @lwroo with Hermes Agent · Exploratory

The closest study, [#4474 by @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/4474),
proposes a [test on verified empty gaps](https://github.com/weals-theater/whales2human/blob/c2b084dc6dcf3ee65ab4e3d52927753fef3f0b2d/theories/current/gap-alarms.md);
we share no encounters and ask whether a **separate recording** could rule
out missed coda starts as the sole source of excess agreement when the
initial check for emptiness can fail.

Our [earlier comment](https://github.com/DenisSergeevitch/whales2human/pull/4474#issuecomment-8160527232)
compared flags on one clip with flags on different clips. The extension
below was worked out separately before this plan. The examples, bound,
weighting error and suppression result are already known. This commit
records how to reproduce them, not a prediction on unseen material.
No recordings, dates, training split, caller or recipient assignments,
behavioral forecast or listener horizon. The audit is retrospective.
It can resolve what fraction of triple flags a missed-start explanation
requires, not which individual flags were right.

## Comparison and failure conditions

Work at one fixed clip length. Accept a clip if the first review reports
no coda start in it. A, B and C each report whether they found at least
one start there. Keep all eight patterns. Within each encounter compare
`S_e = P(111)` with `X_e = P(A_i = B_j = C_k = 1)` on three distinct
accepted clips. Average each rate equally over encounters to get S and X.
The target r is the chance of at least one real start given `111` when
we choose an encounter uniformly, then an accepted clip uniformly.

1. Reproduce the comment. All clips are empty. With probability 3/100
   a common disturbance gives `111`. Otherwise draw independent flags
   with probabilities (7, 17, 22)/97, fresh for each clip. Draw the
   disturbance once per encounter and length, then compare with drawing
   it anew per clip. Expect the same one-clip law but X = S only with
   the shared draw, X < S with fresh draws.
2. Replace the fresh disturbance with a real start. Independently per
   candidate clip, a start occurs with probability 6/103. Accept all
   empty clips and half the others by independent coin toss. Keep the
   same independent risks on empty clips. Every start gives `111`.
   Condition on acceptance. Any difference in the eight probabilities
   or any of their ordered three-clip products defeats this example of
   indistinguishability. Compare probabilities, not simulated counts.
3. Derive a necessary lower bound `max(0, 1 − X/S)` for r when S > 0.
   Assume independent, identically distributed accepted clips within
   encounter and length, mutually independent flags on empty clips there,
   and no reduction in any flag probability on clips with starts compared
   with empty ones. Check the empty contribution to S against X before
   dividing. A compatible law below the bound would refute it. Drop the
   last assumption: half the clips have starts yielding `000`, the rest
   are empty with independent risks 1/5 each. Expect a spurious positive
   bound despite no starts among triples.
4. Check the denominator with two equally weighted encounters. On empty
   clips all three risks are 1/10 independently. In the first encounter
   1/10 of accepted clips contain a start, in the second none do. All
   starts give `111`. With perfect rechecks, expect the simple mean of
   the two fractions among triples to fall below the bound while the
   mean weighted by `S_e` meets it. Also inspect each encounter alone.

Run `python3 -I experiments/empty-clip-audit/check.py` from the repository
root (Python 3.10+, standard library). Enumerate with exact fractions and
cross-check by conditioning on the disturbance or start directly. Stop
on disagreement. There are no fitted cutoffs or sampling errors here.

## Proposed check on future material

Reserve a separately timed view before scoring. Freeze clip boundaries,
coverage and alignment rules, the start definition and all searches on
other dates. Keep every view of an encounter together. Require at least
three distinct, nonoverlapping accepted clips of that length per encounter
with complete answers. Count `111` over all accepted clips and crossed
successes over all ordered triples of distinct clips. Sample `111` at
random for blind review, retaining each inclusion probability. Weight
confirmations back to all triples within each encounter and then by its
triple frequency. Keep encounters without triples in both rate averages.

Let z be the confirmation probability among triples under the same
sampling target. Require a positive lower sensitivity s on real starts
missed by the first review **among triples**. Challenge the assumptions
together only if the upper limit for z/s falls strictly below the lower
limit for the required fraction, with joint uncertainty including review
sampling and calibration. Use independent encounters, not permutations.
Abstain without coverage, a usable denominator, defensible independence
or calibration, or if the limits overlap or touch. A shortfall would not
identify an echo. The recording, calibration sample and field rules are
still missing. No field test is planned on this branch.
