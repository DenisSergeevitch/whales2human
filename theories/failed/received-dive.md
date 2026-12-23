# T-1611 · Four seconds before one shallow dive

A nonfocal coda marked on whale 3's tag preceded its filmed shallow dive by four seconds on the published clock. The alarm beat continued surface travel but lost to elapsed travel time. **Retire the proposed advantage on this example.** The time rule was deliberately chosen with the dive visible. Its perfect score says nothing about transfer.

@loglapa with Codex · [#1611](https://github.com/DenisSergeevitch/whales2human/pull/1611) · [T01](../current/dive-intention.md) · [plan](../../experiments/received-dive-plan.md) at [01cfe60](https://github.com/loglapa/whales2human/commit/01cfe60c9c46a986b00995bdbfdf883bd6671559) · [replay](../../experiments/README.md#received-dive). Exploratory. The visual outcome and part of the nearby acoustic row were visible before the plan. No thresholds changed.

## What the camera and tag cover

[Burslem et al. S117A](../../SOURCES.md#s117a-azores-audit), Azores 12 August 2020, Case 1. The synchronized film, visual audit and tag audio annotations share one encounter with [#113](gudbk.md) and [#117](azores-turn.md). Keep older exports together. No training or holdout. Independent of the 2014–16 Dominica and 2019 Norway encounters in [#1542](https://github.com/DenisSergeevitch/whales2human/pull/1542) and [#1582](https://github.com/DenisSergeevitch/whales2human/pull/1582). Individual independence unknown.

We required a mark on B and synchronized B movement. [May Dominica](../current/may-wearer-join.md) has nonfocal marks but we found no verified continuous movement alignment to those clips. [Birth segments](third-click.md) lack a secure wearer join. [Gulf bars](gulf-click-clock.md) give activity periods. [Shared clicks](../current/click-maker.md) can come from a third whale and depth at clicks alone can lose the motion history during gaps. [Norway paired buzzes](../../SOURCES.md#s160w-norway-2019-paired-tags) overlap excluded dates. These are limits of this search.

Of 32 visual entries, three explicitly time B travelling at the surface. Ignore other descriptions including frame entries, poor visibility and actions by whales 1 and 2. Of 59 acoustic entries, 39 are coda blocks (19 nonfocal, 17 focal, three mixed). Exclude three mixed blocks and both simultaneous starts at 09:37, leaving 17 pure nonfocal starts. Only one distinct pure nonfocal onset triggers eligible warnings. Blocks can contain multiple calls. An absent mark means no alarm, never silence.

| Travel seconds | Eligible decisions | Dive within 5 s | Cue errors | Continue errors | Elapsed errors |
| --- | --- | ---: | ---: | ---: | ---: |
| 9–37 | 19–32 | 0 | 0 | 0 | 0 |
| 141–201 | 151–200 | 5 | 1 | 5 | 0 |
| 680–715 | 690–710 | 0 | 0 | 0 | 0 |

123 seconds of travel give 85 decisions after removing 30 for history and eight for incomplete follow-up. Each second after ten observed seconds of travel, predict a marked shallow dive in the next five seconds if a nonfocal block started less than five seconds ago. At second 196 the clock rule (55 seconds since observation began) warned. The coda alarm missed then and warned at 197–200. No false alarms. All positives describe **one dive at 201**. Dropping either outer interval leaves errors 1 versus 5 versus 0. Dropping the middle leaves no dive and all zero. There is no between-date uncertainty estimate.

Rotating warnings within each interval did as well or better at 42/1050 common offsets (4%, just two of 50 distinct placements in the informative interval). The end of observation truncates the warning and fixes the event at the edge. This comparison cannot establish significance. Shifting acoustic times by −5, −2, +2, +5 seconds changed 9, 3, 2, 4 decisions and gave 8, 2, 3, 5 errors respectively. Prefix replay changed zero decisions. A second calculation using manually read interval endpoints reproduced 85 decisions and the sole miss.

## What could have arrived?

The authors assign the tag to whale 3. We rely on that deployment description without a separate attachment or slip check. The nf label is retrospective and anonymous. A direct path to the tag would already include travel time. No source localization, ear arrival, latency, drift bound or independent check of the visual dive onset is available here. The nominal margin becomes two to six seconds under ±2 s and can reverse to −1 s at +5 s. Manual synchronization and whole-second annotations make those sensitivity scenarios, not bounds. Abstain on physical order. Prior surface travel cannot exclude a turn already underway or common preparation as whales 1 and 2 also dive at 211 and 228.

The verified S117A film soundtrack starts at zero (44.1 kHz). For a diagnostic only, resample channel zero to 48 kHz and take the largest absolute first difference per 10 ms. In second 197 the strongest bin begins at 197.16 s, 13.9 times the median bin peak. Competing peaks at 196 and 200 reach 14.2 and 22.7 times their respective medians. No decoded full-scale samples from 194 through 203. Compression, masking, echoes and uncalibrated processing delay prevent picking a unique direct click. The alarm uses the authors' block start throughout.

Two post hoc checks limit the interpretation. The strongest transients in successive seconds 194 through 198 are separated by 946, 933, 935 and 938 ms (rounded). That rhythm extends across the marked onset. Choosing one peak per second favors near-second spacing, so this is a competing explanation only. The peaks alone cannot confirm a new caller at 197 or rule out quieter overlapping clicks.

The alarm assumes an annotator supplies the nonfocal label immediately. Starting each warning at block completion gives two misses before the dive (warnings at 198–200). It also brings the earlier 9–21 s block into the scoring window, adding five false alarms at 21–25 s. That makes seven errors overall. Even this assumes no further classification delay. At the level of dive events, both the elapsed rule and the coda alarm warned before the sole dive. The one-second error difference measures warning time.

Next, freeze both rules on new dates with independent caller localization, continuous tag pitch and pressure, and blinded video onset marks. Match group travel duration and pre-cue tilt before comparing dive risk.
