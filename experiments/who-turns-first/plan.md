# Plan: is one whale of a pair always the first to change course?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Data.** GPS fixes and depth by Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. No sound. Hashes in the scripts.

**Why.** If one whale leads, the other's change should come later. One hour apart nothing was left, so a delay must be shorter.

**Test.** The news of an hour on steps of half an hour. For each pair with at least 15 steps within 5 km (7 pairs): agreement of the first whale's news with the second's half an hour later, less the same half an hour earlier. Score: sum over pairs of the size of this lead. Chance: in every six hours the two whales change names at random, 9,999 times.

**Rule.** p ≤ .05: pairs have a steady leader. Otherwise "not shown".

**Power** (`first.py --plan`, one whale made from the other's track, seen at its own fix times, with a wander of its own and GPS error). A steady delay of 5 minutes is found in 35% of tries, 10 minutes in 98%, 15 and more in all. False alarms 8% of 200, so a p just under .05 counts as weak.

**Also planned.** Each pair alone, and steps of one hour.

**What a no would not show.** That nobody leads. Leaders may change from turn to turn, or follow within minutes.

**Seen before writing this.** In `research/shared-turn` companions within 5 km agreed at +0.70 in the news of an hour, that is in what their own last one and three hours do not foretell. That score, its checks by distance and pair, and agreement one hour apart (+0.05) are known. The question of this plan has not been scored.
