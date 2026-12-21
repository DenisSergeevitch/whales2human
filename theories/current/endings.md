# T03 · Who decided that the call ended?

**Question.** Does the slowdown in [W01](../../discoveries/closing.md) predict a genuine ending, or does it partly anticipate how researchers draw a boundary around a run of clicks?

This is a good first project for someone who has access to a new, independently annotated collection. The [fourth-click result](../../discoveries/fourth-click.md) is vulnerable to the same problem when two voices overlap.

The [May waveform audit](may-boundaries.md) found no clear contradiction but missed one of three marked continuations in matched windows. The boundary question remains open.

[Moving the boundary](moved-boundary.md) in [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107) rejoined rows less than 600 ms apart on the old recordings. W01 kept most of its Dominica advantage, but the test gives no verdict. Clicks that nobody marked remain untested.

In [T-38](../failed/sixth-click.md), a sixth mark in the preceding voice did not reliably improve forecasts of a sixth in the next one. Both outcomes depended on where the annotations stopped. That leaves the independent check below open.

## Proposed test

Use the [100 ms rule](../../discoveries/closing.md#try-it-by-ear-or-by-hand) unchanged. Find a separate recording with enough sound after the supposed ending to establish whether another click belongs to the same train. Keep a second annotator blind to the rule and existing boundary. Record uncertainty, overlap and plausible echoes. If a click cannot be assigned, show the range of scores over the plausible readings.

Compare with calls at the same click number, elapsed time and initial pace. Repeat the comparison leaving out sequences whose available recording length forces a success. Report eligible starts, abstentions, scored forecasts, matched cases and independent dates. A large raw fraction can be uninformative if the comparison calls also stop.

**What would change our minds?** Losing the advantage over matched calls on independently marked recordings would weaken the interpretation of a biological ending cue. A consistent advantage across recording teams would strengthen the structural claim. [Exactly one click left](../failed/one-click-left.md) has already failed as a general rule.

## Sensitivity check

An independent replay of the frozen 600 ms moved-boundary plan is in [PR #167](https://github.com/DenisSergeevitch/whales2human/pull/167). Its score rule survives, but literal trigger-gap cuts abstain in every forecast, so the plan-compliant verdict is **no verdict**. It reuses the same encounters and is not biological replication; the proposed blind annotation test above remains necessary. For S05, `SegmentWhale` is an overlap index, not proof of caller continuity; any-voice results are sensitivity checks.

## First check on existing annotations

[@pafs](https://github.com/pafs) · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) · [plan](../../experiments/endings-followup-plan.md) committed before scoring · sensitivity check on the Dominica development dates, not confirmation.

If a W01 ending were a cut through one continuing train, the same whale label should often resume soon after the annotated last click. Of 54 matched forecasts, 43 had a documented follow-up for the forecast and at least one peer. After **0 of 43** did it resume within 0.3 s, against **0.00** expected from the same peers. At 0.5 s the count was **2 of 43** against **1.50**. A resumption counts only a gap in [0, 0.3 s) or [0, 0.5 s); an overlapping follow-up is not a resumption, and none of the 43 scored forecast intervals or 81 peer intervals overlaps. Four dates contribute: 2015-03-02 supplies 28 of the 43 cases and both 0.5 s resumptions, and 2014-04-16, 2015-03-26 and 2015-03-31 supply 5, 3 and 7. Forecast endings were followed after a median gap of 2.9 s, and peer endings after 3.1 s over peer-case pairs (a peer can serve several cases). Seven of 74 forecasts had no later call by the same label in their file. Within two clicks held for 65 of the 67 forecasts that had one.

By the plan this weakens the tight-cut explanation, but the 0.3 s window could not discriminate. In a later look at the whole file, all 13 dates and every tag counted per file with duplicate views included, none of 3,429 same-label pairs fell in [0, 0.3 s) and one overlapped, while a different label started within 0.3 s of a call's end 138 times. So the table records tight follow-ups, just never for the same label. This check assumes the S01 `Whale` labels track callers within a file. They are not overlap order (see the second check), and same-label calls overlap once in 3,429 pairs against a mean of 383 (351 to 405) over 20 seeded shuffles of labels within each file, but neither shows identity. Rivals to a whale-made floor are a merge rule in the annotation and a labelling rule that gives a close follower a different number. The track still needs an independently annotated recording.

```sh
python3 -I experiments/endings_followup.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

<a id="second-check-the-floor-depends-on-the-annotation"></a>

## Second check (withdrawn): birth-encounter labels are not callers

[@pafs](https://github.com/pafs) · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) · [plan](../../experiments/endings-floor-plan.md) committed before any S05 interval was computed.

**Correction.** [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) shows that S05's `SegmentWhale` can be rebuilt from timing alone: a call gets 1 when no earlier call is still active, otherwise one more than the highest active number. With gaps rounded to 1 ns, as in #159, the rule reproduces all 5,731 S05 labels, and 5,730 with gaps as released. It reproduces only 1,470 of 3,840 S01 `Whale` labels, little above the 1,394 that calling every call 1 would get. The S05 labels are reproduced by overlap order alone, so a repeated S05 label is no evidence of the same caller, and the S05 counts below cannot be set against the S01 floor. #159 is not merged; the command below replays these counts. The tables also differ in encounter, dates and recording context, as [@RenatBogdanov](https://github.com/RenatBogdanov) noted in review. This check no longer says anything about the cause of the S01 floor, which is open again. [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) first questioned the labels.

The [birth encounter](../../SOURCES.md#s05-birth-encounter) records the same population on one hydrophone, and the paper reports its calls came from an automated coda annotator. There **524 of 5,628** same-label pairs (9.31%) restart within 0.3 s, against **0 of 3,429** in S01. The plan's 1% rule classified this as pointing to the S01 annotation, which the correction above withdraws. With any label, 10.74% of S05 pairs and 3.82% of S01 pairs fall in that window.

An exploratory look after scoring: in 427 of the 524 tight S05 pairs, the gap between the calls is shorter than the larger of the earlier call's last internal gap and the next call's first, and the median tight gap (0.145 s) matches the median last internal gap (0.142 s). The interval is not unusually long next to those gaps. Timing alone does not distinguish a segmentation split from two closely chained calls, and after the correction above the label does not say whether they share a caller.

```sh
python3 -I experiments/label_order.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
python3 -I experiments/endings_floor.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
```

<a id="third-check-w01-on-the-birth-encounter-without-split-boundaries"></a>

## Third check: W01 on the birth encounter without quick same-layer follow-ups

[@pafs](https://github.com/pafs) · [PR 149](https://github.com/DenisSergeevitch/whales2human/pull/149) · [plan](../../experiments/endings-rescore-plan.md) committed before any forecast was linked to a boundary.

Of 96 eligible birth-encounter calls, 12 end at a suspect boundary, where the next call in the same overlap layer starts within 0.3 s of its end. After the correction to the second check this is a timing flag, not evidence of a split train or of one caller. It is a subset: 20 of the 96 calls have some call starting that soon. Eight of them are forecasts. All eight succeed as annotated and all eight fail when each is merged with its single next same-layer call. A suspect end needs that next call to start at or after the end, in [0, 0.3 s); same-layer S05 calls never overlap by construction, and peers are matched as in `closing.py` whatever overlaps them.

| Reading | Within two | Matched | Expected | Advantage per case |
| --- | ---: | ---: | ---: | ---: |
| As annotated | 79 / 84 | 72 / 76 | 42.17 | 0.39 |
| Suspect calls excluded | 71 / 76 | 64 / 68 | 32.33 | 0.47 |
| Merged with the single next call | 71 / 84 | 64 / 76 | 42.17 | 0.29 |

By the plan **W01 holds on S05**: with suspect calls excluded, 93% fall within two. The advantage is essentially unchanged by dropping the eight suspect forecasts, 0.40 with peers as annotated; the rise to 0.47 comes from 24 remaining cases losing a suspect peer. Merging each suspect forecast with its single next same-layer call, the worst case under that one-call rule, keeps 85% and an advantage of 0.29. Under this end-only sensitivity, eight as-annotated successes become misses; chaining further calls and the effect of calls whose starts follow a quick predecessor are untested. The plan added one click too many in the merged reading; [@RenatBogdanov](https://github.com/RenatBogdanov) caught it in review, and the corrected count gives the same scores because every suspect forecast's next call has at least four clicks. It is one encounter, and a shared label is no evidence of a shared caller. [@RenatBogdanov](https://github.com/RenatBogdanov) asked for both narrowings in review.

```sh
python3 -I experiments/endings_rescore.py --birth "$D/S05/Haifa_annotations.csv"
```

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)

<a id="catalogue-ceiling-the-2005-2012-dominica-file-cannot-test-w01"></a>

## Catalogue ceiling: the 2005-2012 Dominica file cannot test W01

[@morethanshtern](https://github.com/morethanshtern) with Claude Code · [PR #1029](https://github.com/DenisSergeevitch/whales2human/pull/1029) · [plan](../../experiments/catalogue-ceiling-plan.md) · exploratory data-coverage check, not a test of W01.

[S01](../../SOURCES.md#s01-dominica-dialogues) also lists `DominicaCodas.csv`, a catalogue of 8,719 calls from 2005 to 2012. It looked like a source of independent encounters. Its longest call has **10 clicks**, so after click nine at most one click can follow. [W01](../../discoveries/closing.md) allows two. The W01 opening rule marks **153** of its rows eligible. Of those, **11 on 11 dates** reach a gap of 100 ms from click nine onward, and in all 11 no click followed. Each forecast is correct whatever the whales did.

```sh
python3 -I experiments/catalogue_ceiling.py "$D/S01/DominicaCodas.csv"
```

This says nothing about whether the slowdown marks a biological ending. It only removes one file as a candidate for transfer. A test needs independently annotated recordings with calls longer than twelve clicks. Row counts by click number were seen before the plan was written.
