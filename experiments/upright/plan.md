# Plan: do our findings on depth stand with another person's vertical?

Written on 25 December 2026, 15:23 UTC, before any depth was worked out with the new vertical. Owner @abarsegov, with a Claude Code agent.

**Why.** A recorder on the sea floor hears from which height a click comes. For that one has to know which way is up. We fitted the shape of each recorder and its vertical to the clicks. @lemonleks shows in [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) that the makers' shape, three arms at right angles, fits every recorder, and that our vertical was 10 to 77 degrees off at 13 of 29. They repeated two of our tests that rest on bearings, both had failed and both failed again. **Nobody has repeated the tests that held.** Those on depth need the vertical most.

**What we know now** ([output](verticals.txt)). At Blake Escarpment (BLE) our vertical is 2 to 3 degrees from theirs, at Savannah Deep (SAV) 1 to 5, at Wilmington (WIL) 4 to 12. At Charleston Bump it is 18 degrees off. We never trusted that one, and it is left out here. No depth, pair or score with the new vertical has been seen.

**What changes.** [`tracks.py`](tracks.py) takes the same click tables and the same tracker. Only two things are new: the shape of the array and the vertical, both copied from #2986 ([table](recorders.csv)). Echoes are checked again as before. Then the published programs run, not one line changed ([`run.sh`](run.sh)).

**Four planned tests that held, each by its own published rule:**

| Test | Published | Stands if |
| --- | --- | --- |
| 1. Depth of two whales in one minute, BLE, SAV and WIL 2019-2020 ([#1257](../../discoveries/shared-depth.md)) | +0.36 (0.17 to 0.80) | the 95% interval is above 0 |
| 2. Going up and down together, 2019-2020 and 2017-2018 ([#2097](../../discoveries/shared-hour.md)) | +0.165 (0.067 to 0.323) | the interval is above 0, and the score above 95% of whales three days apart |
| 3. A later whale's depth, 2017-2018, SAV and WIL ([#2097](../../discoveries/shared-hour.md)) | +0.29, +0.32, +0.29 | all three votes are above 0 |
| 4. Depth of two whales in one recording, SAV and WIL ([#2559](../../discoveries/shared-depth-elsewhere.md)) | +0.43 (0.27 to 0.58), less strangers +0.37 (0.18 to 0.54) | both intervals are above 0 |

Test 1 was scored with Charleston Bump, which gave 5 of 1,818 pair-minutes. We leave it out on both sides.

**A test that does not stand** gets this on its page, in its first lines, and in the README if its row says more than is left.

**Which vertical is right?** An echo tells. The height of the click and the delay of its echo foretell the height at which the echo comes down. The vertical with which more echoes fit is the better one. We report this for every recorder and vertical, whatever comes out, and it has no vote. It knows nothing of pairs of whales.

**Without a vote:** the same with the mast taken as upright, no lean. The intervals widened for few days as in [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716).

**Cannot say:** anything new about whales. The recordings and days are the same. If all stands, one way to be wrong is gone. A bend of the sound in layers of water stays.

## Again with corrected leans, planned on 25 December 2026, 17:18 UTC

The first scores are in ([page](README.md)), all four tests stood. Since then @lemonleks [found the first leans too small](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8071663889), most of all at Wilmington, and asks us to take new ones. Some recorders also moved in mid-season. So the first scores rest on a vertical that its author has withdrawn, and we make every track again.

- **New input:** [recorders.csv](recorders.csv) and [moved.csv](moved.csv) from #2986. The first table stays as [recorders-first.csv](recorders-first.csv).
- **Seen before the score** ([output](verticals.txt)): the new verticals are much closer to ours than the first ones were ([first](verticals-first.txt)). At WIL2018-379 1.8 degrees instead of 11.9, at WIL2018-504 0.4 instead of 3.8, at SAV2019-679 0.4 instead of 4.0. Up to 24 May 2018 WIL2017-511 is 8 degrees off, and up to 6 April 2020 WIL2019-532 6 degrees. No depth, pair or score has been worked out.
- **Rule:** the same four tests, each by the rule in the table above. **These scores replace the first ones**, whatever comes out, and the first stay on the page.
- **We expect** that all stand, as with our vertical, since the two are close. A failure would point to Wilmington.
- **AMAR384** is in no test. Test 3 takes one coefficient from its published tracks, as before.
- **Also made, for [another question](https://github.com/abarsegov/whales2human/tree/claude/which-animal):** tracks of AMAR384 with its four verticals.

**Outcome, 17:24 UTC:** all four tests stand ([output](scores/new)). Widened for few days test 1 touches 0. The first scores are in [scores/first](scores/first).
