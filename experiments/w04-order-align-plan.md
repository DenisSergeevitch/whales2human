# Plan · Can coda order place the W04 hits on the master tapes?

Owner @vsem-azamat · agent: Claude (Opus 5.6) in Claude Code · written 2026-12-23, committed before any event time was read and before the method was run on a real tape · branch `w04-order-align` · **exploratory**

## Why

[#1818](https://github.com/DenisSergeevitch/whales2human/pull/1818) could not place any of #28's seven W04 hits on the museum's Watkins masters ([result](../theories/current/w04-recount.md#on-the-museums-master-tapes)). On a half-hour tape a click pattern fits by chance too often. S28V has no time column, but its coda numbers may follow tape time. If they do, the neighbours of a coda narrow the search from half an hour to the gap between them.

**Question.** On each tape, do codas with higher S28V numbers start later? If so, does the window between located neighbours hold exactly one fit of a case, where foreign codas rarely fit?

**What this cannot do.** The masters hold 4 of the 7 hits, and [#63](https://github.com/DenisSergeevitch/whales2human/pull/63)'s guard needs 5. No outcome here gives a verdict on [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) or moves W04. These are recordings already used.

## Data

- [S28V](../SOURCES.md#s28v-caribbean-repertoires) workbook, sheet `FULL`: coda number, tape, year, click count, intervals.
- Detected peaks of the 39 [S1818M](../SOURCES.md#s1818m-watkins-master-tapes) channel files of 11 tapes, from #1818's detector, unchanged. Those of 81032, 90009, 90033 and 90040 are in [`w04-master-recount-peaks/`](w04-master-recount-peaks/).
- #28's case table, SHA-256 `71aa89c7…ac60`.

## Rules

**Event.** As in #1818: a chain of detected peaks that reproduces every annotated gap within 3 ms. Fits on several channels within 0.1 s are one event, and the view with the smallest maximum error `e` counts.

**Ordinary codas.** S28V codas of the tape with at least 4 clicks that are not a case, an unmatched sharp case or a peer of #28. Only these build the chain and choose the scale. Cases and peers play no part in either.

**Weight of an event.** A coda with `n` clicks has `w = −ln(λ × (max(e, 0.3 ms) / 3 ms)^(n−1))`, capped at ln 1000. `λ` is the larger of two numbers: the mean number of events per foreign coda with the same click count on this tape (100 random codas from other years, 9–12 clicks pooled, at scale 1, at least 0.01), and the coda's own number of events minus one. Events with `w ≤ 0` are dropped.

**Chain.** The heaviest set of events, at most one per coda, in which start times strictly increase with coda number.

**Scale.** One factor per tape multiplies all annotated gaps: 0.900 to 1.120 in steps of 0.005. The scale with the heaviest chain is used. Ties go to the scale nearest 1.

**Order test.** The coda numbers of the tape's ordinary codas are shuffled 199 times. Each shuffle takes its own best scale. `p = (1 + shuffles that reach the observed score) / 200`. **A tape is ordered if p ≤ 0.01.** On a tape that is not ordered, nothing is placed.

**Window.** Anchors are chain events with `w ≥ 3`. The window of a case runs from the latest anchor with a lower number to the earliest anchor with a higher number. The tape's start or end replaces a missing anchor.

**Placed.** A case or peer is placed if exactly one event at the tape's scale starts inside its window, and fewer than 5 % of 300 foreign codas with the same click count have **any** event there. #63's gate counts foreign codas with exactly one event. This gate is stricter, because a crowded window gives several events and would pass the old one ([review of #1818](https://github.com/DenisSergeevitch/whales2human/pull/1818)).

**Check on ordinary codas.** On each ordered tape, ordinary codas with at least 5 clicks that are not anchors are searched in their own windows. The output gives the share with a fit beside the share of 40 foreign codas per window. If the two are close, the windows are not informative.

Random draws use `random.Random(1)` for the order test and `random.Random(2)` for the windows. The method is [`w04_order_align.py`](w04_order_align.py). `--selftest` runs it on simulated tapes: codas in order at scale 1.05, the same with shuffled numbers, and codas that are not on the tape.

## Outcomes, fixed now

- **No tape is ordered:** order cannot place the hits. The route is closed, and only times from the annotators can help.
- **Tapes are ordered but no hit is placed:** reported per hit with its window and the reason.
- **At least one hit is placed:** #1818's blind count runs on the placed codas with its [protocol](w04-master-recount-protocol.md), clip rule and two independent counters. A dated note first lists which ordinary codas serve as controls. The result is per hit and descriptive.

**Strongest rival.** Codas come in bouts, and a regular pattern fits many places inside a click train. A chain could then grow through dense stretches without a single true match. The shuffles keep every pattern and every event and break only the order, so that chain is as heavy under shuffling.

## Already examined

- Everything in #63 and #1818, including the located, ambiguous and no-fit status of every case and peer. No event time was printed or read there.
- The sequence of click counts by coda number on all 11 tapes. On 81031 the seven-click codas are consecutive, which suggested this test.
- Fits at scale 1 on the four tapes with hits, own codas against 300 foreign codas with at least 7 clicks: on 81032 all 7 own codas of at least 7 clicks fit, against 1–10 % of foreign ones. On 90033 the last three codas by number (19900684, 19900685 and hit 19900686) have no fit.

## Dated note 1, 2026-12-23, after the order test and before any clip was cut

**Outcome of the order test** ([output](w04-order-align.txt), commit `300cbc6`). Six of the 11 tapes are ordered: 81031, 81032, 84015, 90036, 90039 and 90040. Each has p = 0.005, the smallest value 199 shuffles allow, and a best scale of exactly 1.000. Five are not: 90007, 90008, 90009, 90011 and 90033, with best scales from 0.945 to 1.115. One hit is placed, 19810347 on 81032. Hit 19900668 on 90040 has two fits in its window and is not placed. Hits 19900339 (90009) and 19900686 (90033) are on tapes that are not ordered.

**Other digitisations, exploratory, fixed here before any of them is searched.** All five tapes that are not ordered were searched in files at 192 kHz, because #1818 took the digitisation with the highest sample rate. Five of the six ordered tapes are at 60.6 kHz. S28V may have been annotated from another digitisation than ours. Three set-aside files were already downloaded: `90033CH4.wav` (60.6 kHz) and `90007ch1 44kHz.wav` and `90007ch3 44kHz.wav`. Each tape is run again on those files alone, with every rule above unchanged. A tape that is ordered there uses that digitisation from then on. The first results stay in the output.

**Clip set.** It follows rules 3 and 4 of [#1818's plan](w04-master-recount-plan.md), with "located" now meaning placed (cases and peers) or anchored (ordinary codas): all placed cases and peers, then for each tape with a placed case the frozen draw of 2 long and 2 short ordinary codas and the extension of up to 8 more of each, from `random.Random(63)` per tape. Draws that are not anchored get no clip and are listed. `--clip-plan` prints the set, without clip IDs.

**Controls.** Accuracy is the share of ordinary short codas (5–6 clicks) in the set whose agreed N equals the annotated count. Below 80 %, or with no such coda, the count is flagged unreliable. The base rate of SPLIT, ECHO and AMBIGUOUS comes from the ordinary long codas.

## Dated note 2, 2026-12-23, after the other digitisations and before any clip was cut

90033 is ordered on `90033CH4.wav` (p = 0.005, scale 1.000, chain 228 against at most 111 after shuffling). On our 192 kHz files of the same tape it was not. 90007 is not ordered on its 44.1 kHz files either. **The digitisation decides.** Seven tapes are now ordered, all at exactly 1.000, and six of those seven files are at 60.6 kHz.

Hit 19900686 is still not placed. On `90033CH4.wav` its window (203.8 s) holds no fit, and the other three channels of that digitisation are not in our set. Nothing else on 90033 is placed.

The clip set therefore comes from 81031, 81032, 84015 and 90039, as dated note 1 fixed it. **One of the seven hits is in it.** The two counters are fresh agent sessions that receive only the protocol, the clips and a neutral task text. The agent that wrote this plan does not count.

## Dated note 3, 2026-12-23, after cutting and before counting

42 clips were cut: hit 19810347, non-hits 19810260, 19810343 and 19840161, five peers (19810258, 19810259, 19810265, 19810334 and 19900472), 11 ordinary long codas and 22 ordinary short ones. The sealed key's SHA-256 is `7a07c1214366cbc5e5f943298e32a74fb35193e923e6a282543a1405122d9b98`. The clips and the key stay outside the repository.

## Dated note 4, 2026-12-23, after unblinding

The result is on the [T-63 page](../theories/current/w04-recount.md#placed-by-order-on-the-tape-and-counted-blind). Both counts were filed before the key was opened (SHA-256 `20f74779…65e5` and `78222c4e…382d`), and the scoring script is the one committed at `870affa`. The verdict rule was not changed, although both counters gave the hit seven clicks and it returns AMBIGUOUS. After the count, `--anchors` was added to write the anchors' start times, and `--peaks` now accepts several folders. Neither changes a result.

## Dated note 5, 2026-12-23, before the stereo files of 90009 and 90033 are searched

The museum also holds each of these tapes as two stereo files: `C12` (channels 1 and 2) and `C34` (channels 3 and 4). By their size, those of 90033 are at 60.6 kHz. They were set aside until now. This step was chosen after the first count was opened, because hits 19900339 (90009) and 19900686 (90033) are on these two tapes.

**Rule.** Each stereo file is split into its two channels, sample for sample. For each tape, the four channels of `C12` and `C34` are searched together and no other file of that tape is used. The detector, the event rule, the weights, the scales, the order test, the window and the 5 % gate are unchanged. This replaces the earlier runs of the two tapes only for placing cases. The earlier outputs stay.

**If a hit is placed,** a second blind set is cut: every case and peer newly placed on these two tapes, then for each tape with a newly placed case the draw of ordinary codas fixed in dated note 1. Two fresh counter sessions get the same protocol and task text. The verdict rule and `w04_order_score.py` stay as they are, so the second set has its own accuracy check. The hit already counted is not counted again.

**If none is placed,** that is reported and nothing is cut. The masters can place at most four of the seven hits, so #63's guard of five cannot be met either way.

**Header fact, noted before the search.** All these files declare one channel at 121,200 Hz. They hold two interleaved channels at 60,600 Hz: the correlation between neighbouring samples is 0.10–0.18, and between every second sample 0.98–1.00. [`w04_split_stereo.py`](w04_split_stereo.py) checks this and splits them.

## Dated note 6, 2026-12-23, after the search of note 5

Both tapes are ordered on their 60.6 kHz files, at scale 1.000 and p = 0.005 (90009: chain 216.0 against at most 101.9; 90033: 215.3 against at most 110.7). **No hit is placed.** 19900339 has two fits in a window of 741.7 s, where 9.3 % of foreign codas fit as well. 19900686 has none. One peer, 19900356, is placed. As note 5 fixed, no clip was cut and nothing was counted.

Five of the 26 codas of 90033 that are anchored both on channel 4 alone and on all four channels start 0.70–0.78 s earlier in the second run. They may be a coda and its echo. A rule that treats two fits at such a distance as one coda was considered and not applied here, because it would be written after seeing which hits have two fits.

## Dated note 7, 2026-12-27, after the maintainer's review

No rule, search or count was changed. Three things on the [result page](../theories/current/w04-recount.md#placed-by-order-on-the-tape-and-counted-blind) were corrected.

- **Two clocks, no echo.** The echo explanation in note 6 is withdrawn. Channels 3–4 lag channels 1–2 by a growing offset on 90009, 90033 and 90040. The five starts that moved by 0.70–0.78 s on 90033 are the same codas on the other clock. [`w04_order_clocks.py`](w04_order_clocks.py) measures the offsets on the anchored codas ([output](w04-order-align-clocks.txt)).
- **Start times.** `w04-order-align-anchors.csv` keeps its first five columns unchanged and gains `file`, `clock`, `other_file` and `other_start_s`.
- **Blind count.** The conclusion is limited to the number of clicks. Both count sheets and the counters' method notes are now in [`w04-order-align-counts/`](w04-order-align-counts/), and the scores have the clip name.

**Now seen.** The times and channels of the two fits of 19900668 and 19900339 were read for this check. Any search with aligned clocks is therefore post hoc.
