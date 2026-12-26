# Plan: must two whales be up together to change course together?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Data.** GPS fixes and depth by Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. No sound. Hashes in the scripts.

**Why.** At the surface whales can touch, see and hear each other. Below, only sound is left at these distances. If the common change of course needs a meeting at the surface, it should be weaker when there was none.

**Test.** Pair-hours within 5 km of whales with a depth record (144, 12 pairs, one season). Joint time up is the number of seconds both were above 10 m from an hour before the change to its end. Pair-hours are split at its median. Score: agreement with much joint time less agreement with little. Chance: the labels of six-hour blocks change places, 9,999 times.

**Rule.** Two-sided p ≤ .05: joint time matters. Otherwise "not shown". Also reported: the agreement in pair-hours with less than one minute together (12% of them), which is the direct answer to "must they meet?"

**Power** (`meet.py --plan`). .8 against .5 is found in all of 300 tries, false alarms 7%. The made-up news is independent from hour to hour, so the real power is lower.

**Also planned.** Under three minutes, lowest and top quarter, joint time beyond what the two shares of time up foretell, 0–2 and 2–5 km apart.

**What a yes or no would not show.** Two whales may be up within hearing or 4 km apart, the score does not tell. Agreement without a meeting is no proof of sound: both may answer the same food.

**Seen before writing this.** In `research/shared-turn` companions within 5 km agreed at +0.70 in the news of an hour, that is in what their own last one and three hours do not foretell. That score, its checks by distance and pair, and agreement one hour apart (+0.05) are known. The question of this plan has not been scored.
