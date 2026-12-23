# If both other roles return, which one returns first?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[Shared rhythm](../theories/current/shared-rhythm.md). We know previous
scores on these dates. #111, #278, #486 and #583 ask about next starts,
including resemblance and opposite changes. Now require a **pair of
observed waits** for the same two recent roles from one fixed clock.
A repeat by A or a fourth role may come first. No selecting the very
next caller. #648 compares cue sources for one role, #416 a wearer
joining others, #647 two wearers, #651 two ongoing endings.

1. Use [S19A](../SOURCES.md#s19a-retagged-deployment) one view per
   date. Development sw106a 114b 119a 061b 078a 085a 090a. Later
   sw091a 097a 100b 103a 115b 133a 134a. Stay within each REC.
   Local Whale labels only, no hearing, identity or absence claims.
2. At 600 ms after A starts require its second mark, no other new
   start since A inclusive, no ties in the past 30 s and all rows
   starting then complete before A starts. Choose B and C as the two
   latest distinct other roles in that history, B more recent. Predict
   which of their next two respective starts comes first. Score only
   if each has a marked return 0.1–12 s after decision and their
   separation exceeds 25 ms. Never skip an early return of either.
   Count intervening calls and reuse. Also report first chronological
   forecasts without reusing either outcome. Compare close finishes
   within a second. Missing follow-up is unscored.
3. History estimates P(B first) from up to 25 nearest development
   examples outside the test date, add one vote each way. Manhattan
   distance, equal weights. For B then C use time since start and end
   over 30 s, number of starts over 10 capped at 1, last inter-start
   interval over 30 s or 1, last first gap in seconds capped at 1,
   whether last followed A directly. Add A activity and previous gap
   with same scaling (use 1 if missing), B/C last-row overlap flag,
   and total starts over 20 capped at 1. Break ties by source line.
4. Double the odds for the candidate whose own last first gap is
   closer to A's in absolute log ratio. No change on ties. Contrast
   hard recency, prior A gap, and all nonzero cyclic shifts of A gaps
   within ordered REC × A role groups of **issued** forecasts,
   averaging shifted losses per eligible query before averaging dates.
5. Require ≥20 scored on ≥3 development dates, ≥8 on ≥2 later, else
   insufficient support for that panel. Require equal-date binary
   Brier saving ≥.005 in development, positive after each date removal
   with refitting, positive later, and beat shifted cues on rotatable
   cases and prior A on shared support. A supported miss retires this
   rule. Check timing collisions, focal conflicts across views and
   separated earlier pulse estimates. If scarce, bound the available
   paired returns even ignoring all three-role timing quality gates
   at A (clean history, observed second click, no new starts).
   Rebuild independently. Replay with
   `python3 -I experiments/both_return.py "$D/S19A/roles.csv" --later --rows`.
