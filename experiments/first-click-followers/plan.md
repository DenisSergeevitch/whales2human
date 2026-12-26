# Can one first click still precede a distinct companion's departure?

26 December 2026 · @ivan-magda with OpenAI Codex · Exploratory audit

Closest is [@Danikanik's T-1362](../../theories/current/first-click-cue.md) on exactly the nine dates below, where 24 pairs allowed a departure after the first click against 15.2 shifted, and the excess should survive fixing the physical airgun cutoff **and counting each second start once** if it reflects many distinct possible followers rather than a moving selection window or repeat credits in trios.

I have seen the published outcomes, code and [pressure check](../../theories/current/left-before-click.md), not this contrast. This resolves sensitivity of a catalogue count, with no untouched dates, training, family claim or power to exclude a listener response. [A5](../../theories/failed/thirty-checks.md) instead tested first clicks against the duration of the listener's gap. I will not infer silence, a departure, or who heard what.

## Views, in draw order

Use only Marques and the field teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Local only. Read sss in seconds, first depth z per exact tag/time in file order, sort by time. Use each full listed span except below. Copy [T-1351 groups](../hunt-together/hunt_together.py) and [T-1229 clocks](../companion-stop/companion_stop.py). Add seconds to tag time.

| Date | Prefix | Letters in order with offsets |
|---|---|---|
| 2014-04-29 | sw14_119 | a 0, b 1870.17 |
| 2015-03-02 | sw15_061 | b 0, c 3833.84 |
| 2015-03-19 | sw15_078 | a 0, b 1224.22, c 2466.84 (c through 16316 tag seconds) |
| same date | sw15_078 | c 2466.84 (c from 16376), d 3053.39 |
| 2015-03-31 | sw15_090 | a 0, b 1449.72 |
| 2015-04-01 | sw15_091 | a 0, b 2011.47 |
| 2018-05-20 | sw18_140 | a 0, b 2093.46 |
| 2021-08-03 | sw21_215 | a 0, b 13570.05 |
| 2002-09-11 | sw02_254 | a 40164, b 37731, c 38055 |
| 2019-08-29 | sw19_241 | a 0, b 4230 |

Keep all views per date together, including the two sides of the 078c clock jump. No other pairs, partial dates, or added S01/S06/S19A, Gulf depth or S160W views. Keep 241's sonar exposure. Offsets from coincident clicks on the first seven dates cannot independently establish synchrony. Gulf depth clocks and the Norway offset are inherited, with no assumed bound on drift. A and B denote lists on tags, not verified emitters. Direct paths, masking, attachment, other callers and travel times are unknown.

## Rules

Replay [T-1362](../first-click-cue/first_click_cue.py) and its [secondary check](../first-click-cue/checks.py). Within each group take every unordered pair. For the Gulf keep local times ≥55200 s (15:20, one hour after airguns per [T-1229](../companion-stop/plan.md)). The old program applies this **after** adding fake offsets. For the repair apply it **before** moving either list. Count draws admitting any earlier original Gulf mark, and those admitting marks before 14:20.

* A train starts at the first retained click or after a gap strictly over 300 s, with at least ten marks including it in [start, start+60). Sort train starts by time then tag. Scan adjacent starts A then B from different tags within 600 s inclusive, neither already used in this pair. Require both lists to begin at or before A−300 and no B mark in [A−300,A−3). Claim both starts on acceptance. There is no end padding in this retrospective count.
* A's first listed click is the hypothetical cue. It takes ten clicks to certify the train. This is a necessary timing check selected on later events, never an online forecast. At B's first listed click compare elapsed seconds to its depth in metres divided by 2 m/s. Strictly less time means too early under that speed cap and a zero-depth start. Otherwise call it possible. Omit missing depths after pairing and report them. Ignore travel time, favoring the cue.
* First count possible links as published. Then count distinct possible B starts by tag and original sss across all links, credit if any A qualifies. Report all four combinations of cutoff and unit, by date. Also report each observed pair's early and possible counts and repeated B credits. One A can still precede two different B starts.
* Try to break the result by dropping possible B starts near duplicate sound. Flag once on real retained lists, independent of draws, against **any** group companion. Use [T-1229 shared](../companion-stop/companion_stop.py). For each five-click B window try starts −9 to +9 indices around the first companion click at or after the window start. Require start difference <2.5 s and each of four gap differences <0.002 s. Flag a B start if any B mark in a matching window lies strictly within 60 s of it. Drop after pairing in the repaired distinct count, real and shifted. This is a sensitivity screen, no proof of identity.

## Decision and check

Use NumPy default_rng(20261222), 999 draws in table order per draw. In each group leave its first tag fixed. Independently add choice([-1,1]) times uniform(1200,5400) seconds to each later offset, same shifts for every variant. Preserve intervals and depths, redo selection including gap history. Report mean, central 95% (linear quantiles), and upper rank (1 + draws ≥ observed)/1000. Shifted overlap can vary. This comparison breaks the alignment of shared schedules too.

Require repaired distinct count above shifted mean with rank ≤.05 to retain the nominal excess, otherwise label it unresolved. Require the same after the duplicate screen and leaving out each whole date separately for a robust lead. If the published 38/14/24 and .036 do not replay, investigate before interpreting. No test here can establish a reaction to sound. Recount observed links and the primary shifted tail from source independently. Run `python3 -I experiments/first-click-followers/score.py clall.txt` and likewise `check.py`. Publish aggregates only.
