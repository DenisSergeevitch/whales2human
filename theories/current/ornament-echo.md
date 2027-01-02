# Ornament echo · After one whale's extra final click, the other whale's next coda carried one 2 times in 46, as often as chance

**The frozen rule's verdict is inconclusive (it abstained). No echo was seen, and "found" is not passed.** Reading the result as "not found" rather than "inconclusive" is a judgement made after seeing the result, explained under [Limits](#limits). An *ornament* is an extra final click on a coda (label of Sharma et al. 2024). This study asked whether one whale's ornamented coda makes it more likely that the next coda of a *different* whale is ornamented too. It looked at 1,177 turns in the Dominica dialogue table. In 46 turns the coda heard last was ornamented, and **2** of the answering codas were ornamented. Chance predicts **1.90** for those dates (P of 2 or more = 0.58). The forecast with the cue did no better than the whale's own history (−0.00008 bits per target, within-date permutation p = 0.46). The mirror comparison has no events: the heard coda had 0 echoes in 32 and the unheard one 0 in 34, against 1.17 and 1.47 expected. It therefore cannot separate an answer from a shared moment. The plan required at least 5 echoes before it would score, so its verdict is **inconclusive**. That gate was badly designed: it almost always abstains when there is no echo (see [Limits](#limits)). No calculation of what the study could detect was made before scoring.

Exploratory reanalysis of reused recordings · [plan](../../experiments/ornament-echo-plan.md) and scorer committed in `8de5351eb` before any outcome was computed · @aklto with Claude Code (Claude Opus 5.5, corrections by Claude Opus 5.6) · Stage 4 Listener, check "found": **not passed** · [corrected on 26 December 2026](#corrected-after-an-outside-review-26-december-2026)

## The question

Can the *sound* of one whale's coda forecast the *sound* of another whale's next coda? Copying of click count, type and tempo has been tested many times on these recordings and not shown ([question guide](coda-choice-summary.md)). The ornament is the one sound feature with a published link to another whale's behaviour ([T-1034](ornament-change.md)). That link is to the *timing* of chorusing.

**Nearly the same question was asked before.** [T-38](../failed/sixth-click.md) (@vicistomin, [#38](https://github.com/DenisSergeevitch/whales2human/pull/38)) tested whether a *sixth* click in one voice forecasts a sixth in the next voice. It used seven of the 13 dates here, which supply 38 of the 46 cues, two May 2018 dates and the 2023 birth encounter, and retired the forecast. It counts a fixed sixth mark and does not use the ornament label. This study asks the question again with that label. We found no merged study that scored an ornament as the other whale's outcome.

**Closest merged studies.** All use S01 recordings, so none is independent of this one.

| Study | Dates and rows | What it asked |
| --- | --- | --- |
| [T-38](../failed/sixth-click.md) | 7 S01 development dates and 2 May 2018 dates (346 pairs), then the 2023 birth encounter (1,338 pairs) | Does a *sixth* click in one voice forecast a sixth in the next? Retired: 20 of 57 against 37 of 289, but about 21 expected within recordings, and no reliable held-out gain. |
| [T-1034](ornament-change.md) | 13 dates, 150 ornamented codas against 2,985 others | Does the *timing* of chorusing change after an ornament? Pooled yes, inside a date not established, and not shown for a second whale. |
| [#1052](../../experiments/ornament-time.md) | 13 dates, 150 against 2,877 | The same change, after against before the ornament. |
| [#1053](../../experiments/ornament-agreement.md) | 5 dates with two tags, 407 candidate links, 232 of them on 31 March 2015 | Is the *label itself* the same on both tags? Of 11 links with an ornament on either side, 4 agree and 7 disagree. |
| [T-392](extra-click.md) | 7 development dates (207 starts), then dates already used | Does an extra click forecast *when* the tagged whale calls again? Inconclusive. It also found that for 42 of 150 labels only a later coda fits the definition. |
| [T-1242](../failed/count-convergence.md) | S01 and May 2018 dates, 640 returns | Does the other caller's click *count* move towards the one heard? Not consistently; a single response stayed inconclusive. |
| [T-250](../failed/change-following.md) | 7 S01 development dates (515 cases), then 6 later ones | When a whale *lengthens* its coda, does the reply lengthen too? Retired. S1 below is close to it, in clicks instead of seconds. |

- **Cue.** The authors' ornament label of H. H is the coda of another role that ended last before the target began, at most 10 s earlier.
- **Outcome.** The ornament label of the target T, which is the next coda of role B.
- **Baseline (what B already brings).** Whether B's own previous coda P was ornamented, B's ornament share so far in the recording, the number of its codas, the recording's ornament share so far, the time since P, T's position in its block and P's click count. P started before H and at most 60 s before T.
- **Mirror.** F is the caller's first coda after T began, starting within 10 s of T's end. B cannot have heard F before calling, so if F forecasts T as well as H does, the link is a shared moment and not an answer.
- **Clean turns only.** B did not call between H and T, and no other voice was still calling when T began.

## Result

| Reading | Turns | Ornamented cue | Ornamented target | Both | Expected (by date) | Gain, bits per target |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary, all 13 dates | 1,177 | 46 | 40 | **2** | 1.90 | −0.00008 (coefficient −0.11) |
| Mirror turns, heard cue H | 1,017 | 32 | 33 | 0 | 1.17 | −0.00363 |
| Mirror turns, unheard cue F | 1,017 | 34 | 33 | 0 | 1.47 | +0.00074 |
| Tag wearer is A or B | 803 | 28 | 26 | 0 | — | −0.00029 (coefficient −0.85) |

Eligibility: 3,840 codas. Excluded: 716 with no earlier coda from another role, 497 with that coda more than 10 s back, 936 where B had called in between, 380 with another voice still calling, 134 without B's own coda within 60 s. That leaves 1,177.

The five planned readings were all printed although the gate abstained. Readings 3 and 5 rest on subsets with **zero** cue-and-echo pairs. Their gains and coefficients come from penalised fits with no positive pair and are noise, not evidence in either direction. 1 gain > 0 and coefficient > 0: no. 2 permutation p < 0.05: no (0.46). 3 heard beats unheard: no. 4 positive on more than half of the 4 dates with at least 3 cues: yes (3 of 4), but not because of echoes, see below. 5 positive coefficient among wearer turns: no.

By date, the two echoes fall on 2 March 2015 (1 of 26 cues) and 24 April 2016 (1 of 2). No other date has one.

**Reading 4 is no support for an echo** ([post hoc](../../experiments/ornament-echo-review.txt), section A). Only one of its three positive dates has an echo at all. On that date, 2 March 2015, the gain of +0.52 bits comes from the 442 turns *without* an ornamented cue (+0.54); the 26 cue turns lose 0.01. On 26 and 31 March 2015 there is no echo, and the small gains on the cue turns come with a *negative* coefficient, the opposite of an echo. The fourth date, 10 April 2015, has no echo and a loss.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the gain of 2 March is +0.01 bits on 457 turns, in place of +0.52 on 468, so there is little left to explain. Three of the four dates still gain. All in all it is 2 echoes after 46 cues against 1.94 expected, and the answer stays inconclusive.

### Sensitivities (planned, not deciding)

- **S1 · recounted from click counts, without the authors' labels.** The cue is H having one click more than A's previous coda (within 10 s). The outcome is T having one click more than B's own previous coda P. Result: **1 echo after 54 cues, against 3.43 expected by date** (P of 1 or fewer = 0.125, post hoc). This is the only version whose cue and history use no later coda (see [Limits](#limits)). The coefficient is −0.98. The held-out gain is +0.005 bits, but it comes from the *negative* direction, which is the opposite of an echo.
- **S2 · could one label depend on the other?** In 14 of the 46 cue turns, H and T differ by exactly one click. In all 14, T has one click *fewer* than H. A label based on neighbouring codas could therefore compare H with T. How far it does is not known: comparing each coda with its own caller's neighbours gives 129 of the 151 marks (and 153 codas that are not marked), comparing it with any caller's neighbours 101 (and 305).
- **S3 · without 2 March 2015:** 1 echo in 20 cues, gain −0.0015.
- **S4 · seven development dates:** 1 in 38. **Six later dates:** 1 in 8.
- **S5 · both cues together:** heard −0.69, unheard −0.65.

### Who called (credit)

Callers are the authors' local `Whale` roles. Joined to the retagged table (S19A) on recording and start time within 1 ms, 2,788 of 3,840 rows match. Role 1 agrees with the tag's own `Focal` flag on 2,628 of the 2,631 rows that carry it (3 rows have Focal = 1 on another role). This shows that the two tables agree on the wearer where they join. It does not show that the credit is right, because both tables come from the same project, and 1,052 rows do not join while 157 lack the flag. The credit among the other voices is not checked by this. In 805 scored turns both codas have a first inter-pulse interval (IPI) in S19A. It differs by at least 0.2 ms, a sign of two different body sizes, in 348 of them. The other 457 turns could involve two whales of similar size, or one whale split across two labels. **The 348 (43%) cannot be read as that many pairs of different whales.** The same limit is crossed by P and T, two codas credited to *one* role, in 131 of 810 turns (16%): 5% when that role is the wearer and 24% for the other roles (post hoc, section E). So part of the 43% can be measurement noise or mixed credit.

## Post hoc: what the zero can exclude

[Script](../../experiments/ornament_echo_posthoc.py), written after the frozen run. It does not change the verdict.

- The echo share after an ornamented cue is 2/46 = 4.3%, against 3.4% after other cues. The one-sided 95% upper bound is **13.1%**. This bound treats the 46 cues as independent. 26 of them come from one date, so the true bound may be wider. That was not computed.
- **What the design could detect (corrected 26 December 2026).** This was worked out only after the result. If a *total* share of the ornamented cues is followed by an ornament:

| Ornamented cues answered by an ornament | Gate of 5 reached, 46 independent cues | Rule says "found" (95% range) | "not found" | abstains |
| --- | ---: | ---: | ---: | ---: |
| none, only the rate of that date | — | 1.0% (0.4 to 2.5) | 3% | 96% |
| 5% | 8% | 4.5% (2.9 to 7.0) | 3% | 92% |
| 10% | 49% | 33.8% (29.3 to 38.5) | 15% | 52% |
| 15% | 84% | 66.7% (62.0 to 71.2) | 18% | 16% |
| 20% | 97% | 80.2% (76.1 to 83.9) | 16% | 4% |
| 30% | 100% | 96.3% (93.9 to 97.7) | 4% | 0% |

  The gate column is exact for 46 independent cues. The verdict column plants echoes in the real turns, rebuilds labels, cues and history, and applies the gate and all five readings ([script](../../experiments/ornament_echo_review.py), [output](../../experiments/ornament-echo-review.txt), 400 draws per row, 199 shuffles per draw). It leaves out errors in the labels and any link between cues beyond the turns' own chain. If one ornamented cue in ten had been answered, this design would have said "found" only about one time in three (34%). It takes about one in five to reach 80%.

  *Replaced:* this page first said that a planted 10% share reaches the gate in 83% of draws (38% for 5%, 97.5% for 15%, 99.6% for 20%). Those draws added the share *on top of* the 2 observed echoes. At 10% that makes about 14% in total, so the figure must not be set beside the 13.1% bound, which is a total share.

If the cues were independent, an echo after more than about one ornament in seven would be unlikely on these recordings. They are not independent (clustered on one date, and turns are chained), so the true bound may be wider; this was not computed. A rarer echo cannot be excluded.

## Post hoc after review (25 December 2026)

An independent reviewer read the branch. Its points and what was done:

- **Recount scope.** The recount ([`ornament_echo_check.py`](../../experiments/ornament_echo_check.py)) reproduces the exclusions, every cue-by-outcome table and the abstain verdict. It does **not** recompute the model readings 1, 2, 3 and 5, the sensitivities S1 and S3–S5, or the credit check. The verdict printed by the frozen rule follows from the counts alone. A `--posthoc` section now recomputes, with separate standard-library code, the date-stratified expectation (1.90), P(≥ 2) = 0.580 and the 13.1% bound ([output](../../experiments/ornament-echo-check-posthoc.txt)). The recount was written after the frozen run.
- **One call on two tags.** The scorer builds turns per recording, so one exchange logged on two same-date tags could appear twice. The new check flags a turn when T or H has the same click count and every interval within 2 ms of a coda on another tag of that date: 192 of 1,177. Dropping all of them, including the copy that would be kept, leaves **2 echoes in 42 cues against 1.86 expected (P ≥ 2 = 0.568)**. The first version of this check had a lookup bug and found 0; it was fixed before reporting.
- **Chained turns.** One coda can be the target of one turn and the cue or own-history coda of the next. The permutation does not resample exchanges. This is not fixed, so p = 0.46 is approximate.
- **Cue in the baseline.** Feature 4 (the recording's ornament share before T) includes H itself. This matches the plan. It could weaken the measured gain of the cue; by how much was not computed.
- **Counts.** The label file holds 151 ornamented rows; T-1034's 150 is the number entering the published comparison. Before freezing, the author had read T-1034's date table (2 March 2015 holds 67), which is why S3 exists.
- **Timeline.** The plan and scorer were committed (`8de5351eb`) before the scorer was first run. Git cannot prove that order. The recount, the post hoc script and this section came after the result.
- **Withdrawn.** An earlier draft said about 150 cues would detect a 10% echo share. No script computed that, so it is withdrawn.

## Corrected after an outside review (26 December 2026)

A second reviewing agent, without our reasoning, recounted the result from the plan and got the same exclusions, tables and expectation. The verdict is unchanged. All new numbers are in one [post hoc script](../../experiments/ornament_echo_review.py) with its [output](../../experiments/ornament-echo-review.txt).

- **Reading 4** was explained wrongly. The page named 24 April 2016, which has only 2 cues and is not part of that reading.
- **The 83%** described a total share of about 14%, not 10%. Replaced above.
- **Later codas in the labels** were admitted only for S2. They reach further, see the first limit below.
- **Run time.** The page said "a few minutes" for the scorer. It takes well under a minute.
- **Close studies** #1052 and #1053 were missing.
- **The sentence** "all but one of the five readings went against an echo" contradicted the remark that readings 3 and 5 are noise. Removed.

**After a second check of these corrections, the same day.** Verdict and earlier numbers unchanged.

- **T-38 was missing**, here and in the plan. The page had said that no earlier test was found, and had proposed S04 and S05 without saying that T-38 already used both.
- **"7 of the 46 cues"** holds under one assumed label rule. The count under T-1034's rule, 13, is now beside it ([script](../../experiments/ornament_echo_labels.py), [output](../../experiments/ornament-echo-labels.txt)).
- **#1053** was listed with 13 dates. Its links come from five.
- **"The true bound is wider"** was not computed. It now says "may be".

## Limits

- **Some labels use codas that come after the prediction.** An ornament is defined against the nearest coda before *or after*. [T-392](extra-click.md) already found this for 42 of 150 labels. The plan calls the history features "known when T starts", and that is not true of all of them. How many marks this touches depends on the rule assumed, because the authors' own rule is not known:

  | Assumed rule: one click more than | Fits marked / unmarked codas | Cues H resting only on a coda no earlier than T | Own codas P resting only on T | Without those turns |
  | --- | ---: | ---: | ---: | --- |
  | the caller's previous *or* next coda | 129 of 151 / 153 | 7 of 46 | 8 of 41 | 2 echoes after 39 cues, 1.55 expected |
  | the *nearer* of the two (T-1034) | 126 of 151 / 88 | 13 of 46 | 17 of 41 | 2 echoes after 33 cues, 1.36 expected |

  Such a P counts as ornamented because T has one click fewer. Under the first rule the recording's ornament share includes such a mark in 17 turns. S1 avoids the problem altogether and shows no echo either.
- **No detectability calculation before scoring.** The project's template asks for one when a missing response is interpreted. The plan has none, and the figures above came after the result. A single test of this kind often misses answers: [T-2806](planted-answer.md) hid copied rhythms after about one coda in ten, and none of 16 published tests noticed reliably.
- **The label is noisy, and it is both cue and outcome.** Where two tags may show the same coda, [#1053](../../experiments/ornament-agreement.md) finds the ornament on both in only 4 of 11 links. Those links come from five dates that hold 8 of the 46 cues; none is from 2 March 2015, which holds 26. Such errors could hide a real echo. No figure here allows for them.
- **A caller number is not one whale through a recording.** On the tag of 2 March 2015, which supplies 26 of the 46 cues, the numbers of the other whales start again in each conversation ([T-2595](one-name.md), [T-2618](number-two.md)). B's ornament share "so far in the recording" can then mix whales. That history reaches into an earlier block in 199 turns on all tags (9 cue turns), 190 of them on this one (8 cue turns). Restarting it in each block changes nothing: 2 echoes after 46 cues against 1.91, gain −0.0006 bits, coefficient −0.10 (post hoc, section D). The plan says that label 2 in `sw061b00` "probably holds two voices" ([T-2524](second-voice.md)). That page still says so from pulse intervals, but it could not check any of the 70 suspect pairs there by direction.
- **The abstain gate counted the effect itself.** It required at least 5 targets that were both cued and ornamented. With no echo the expected count is about 2, so the gate almost always abstains when the effect is absent (in 96% of the draws without an echo above). A gate on the number of cues alone, which was met (46 ≥ 20), would have led to scoring. Readings 1 and 2 would then have failed, and with them "found". Read "inconclusive" as "no echo seen, a rare echo not excluded". This is a flaw in the plan, kept as frozen.
- **Reused recordings.** All 13 dates have been used, including by T-1034 for ornaments. This is a reanalysis, not a replication. The planned outcome could pass "found" at most.
- **A recorder is not a listener.** That B's tag (or A's) recorded H does not show that B heard it. Roles are retrospective labels; see the credit check above.
- **The authors' ornament labels** cannot be regenerated from the paper's sentence (T-1034 recovered 126 of 151). S1 uses a rule that can be recomputed and agrees: no echo.
- **Units are not independent.** One cue H can precede targets of two roles, and turns within one exchange share state. The permutation keeps dates and B's previous label fixed but does not resample exchanges.
- **The mirror needs the caller to call again after T.** That is less likely at the end of a sequence, where ornaments cluster.

## What would change this

An echo should be looked for on recordings outside S01 with callers identified separately, for example the May 2018 tags (S04) or the 2023 birth encounter (S05). Neither is unseen for this kind of question: [T-38](../failed/sixth-click.md) already scored a sixth click after a sixth click on two S04 dates and on S05, so a test there would be exploratory. Recordings that neither study used would count for more. Recompute the ornament rule before reading them. Gate on the number of cues, with the size set by a planted-echo simulation run before reading the new data, and keep the unheard mirror.

## Replay

```sh
D=/path/to/data   # the folder that holds S01
python3 -I experiments/ornament_echo.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p" --retag "$D/S01/retag.csv"
python3 -I experiments/ornament_echo_check.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
python3 -I experiments/ornament_echo_posthoc.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
python3 -I experiments/ornament_echo_check.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p" --posthoc
python3 -I experiments/ornament_echo_review.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p" --retag "$D/S01/retag.csv"
python3 -I experiments/ornament_echo_labels.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
```

The last three commands were added after review (outputs: [recount](../../experiments/ornament-echo-check-posthoc.txt), [review](../../experiments/ornament-echo-review.txt), [label rules](../../experiments/ornament-echo-labels.txt)). Each saved file is the full printed output of its command. Until 26 December the first of these three files had a header typed by hand; its numbers are unchanged.

Expected outputs: [score](../../experiments/ornament-echo-score.txt), [independent recount](../../experiments/ornament-echo-check.txt) (standard library, written separately; identical exclusion counts and tables), [post hoc](../../experiments/ornament-echo-posthoc.txt). The recount (second and fourth command) needs only the standard library, the others numpy, the third also scipy. The first command runs 2,000 shuffles in well under a minute. The fifth takes about 20 minutes, almost all of it for the planted echoes.

Sources: [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al. 2024 dialogue table and ornament labels (Project CETI, Dominica Sperm Whale Project); [S19A](../../SOURCES.md#s19a-retagged-deployment) for the credit check only.
