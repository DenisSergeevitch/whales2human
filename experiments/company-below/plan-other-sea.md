# Plan: does the lead of T-1642 repeat on whales of another sea?

Written on 2026-12-22, before any hunt of these whales was scored against a companion's. Claude (Opus 5.6) through Claude Code, for @kateryna-che.

**The lead.** [T-1642](../../theories/failed/company-below.md): in the 10 minutes after a companion's first click fewer hunts ended than the whale's own hunts predict (20 against 28.7), and in the 10 minutes before it the usual number (17 against 16.2). It was chosen after the score. The pairs left in the click table cannot test it: on the near ones with a clock about 3 ends are expected in the window that matters.

**New whales.** Four sperm whales tagged in the Gulf of California on 27 March 2007, by Irvine, Mate, Palacios and Follett ([Movebank](https://doi.org/10.5441/001/1.rj857167), CC0). Three travelled within about 1 km of each other for two days, 4405843 stayed near for 14 hours. `dives.csv` is the table of their 252 deep dives made by @Danikanik in [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540). There is **no sound**. So this tests the timing, not hearing.

**Hunts from dives.** The first click is put 2.9 minutes after the whale passes 10 m going down, the median of 125 Dominica dives with clicks and pressure (S06, S429C). The last click is put 5 minutes before the whale is back at 10 m. In Dominica the whales are deeper and take longer, so this second figure is a guess for shallower dives, and 3 and 7 minutes are checked.

**Score.** As in the lead, with its windows of 10 minutes. For each start of a companion's hunt: does the listener's hunt, at least 5 minutes old, end in the 10 minutes before or after? Expected from the listener's own hunts still going at that age. Chance deals each whale's hunts out again over its own starts. Counted from hour 6 after the last tagging, because #1540 found the whales lined up in the first hours, to the end of the table, with 4405843 up to hour 14.

**Rule.** *Repeated* if both one-sided p ≤ .05: fewer ends after than expected, and a drop from before to after. Otherwise **not repeated**, and the lead is withdrawn from the open tracks.

**Power** ([output](other-sea-plan-output.txt), on dealt-out dives). About 90 ends expected before and 107 after. If 30% of the hunts due to end go on, as in the lead, the rule finds it in 97% of tries. With 15% in 59%. With none it says "repeated" in 2%.

**Seen before.** The pages of #1540 and [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565): these whales were up together more than by chance, mostly in the first hours, did not take turns, and often came up within a minute of each other (27 against 14.4). So this is not blind to their timing. Nobody scored the end of a hunt against a companion's start. I saw the number and median length of each whale's hunts.

**Planned checks, no decision.** Hunts rotated and not dealt, windows of 5 and 7.5 minutes, from hour 3, 12 and 24, 3 and 7 minutes to the surface, the clock from leaving the surface, without each whale, whole records slid by up to 40 minutes, a separate recount.

**Limits known now.** One group on one occasion. A repeat would not tell a listener that stays from a companion that waits. A miss could also mean that shallower whales with shorter hunts behave differently.
