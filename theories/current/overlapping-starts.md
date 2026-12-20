# T-104 · Whales seldom start just after another whale's coda ends; the excess during a coda is smaller than first reported

**Status: open, corrected on 2026-12-20.** In the coda-length right after whale A's coda ends, whale B starts a coda only about **0.55 times** as often as chance. That holds in both annotation tables and under every control we tried. **Whale B also starts *during* A's coda more often than chance, about 1.4 times, not the 1.77 first reported.** Whether that part comes from two whales starting together or from annotation is unresolved. With strict voice controls it moves toward 1. It did not appear on the one date T-104 had not seen.

[Plan, frozen before scoring](../../experiments/coda-overlap-plan.md) · [scorer](../../experiments/coda_overlap.py) · [post hoc challenges](../../experiments/coda_overlap_posthoc.py) · [S19A voice check plan](../../experiments/coda-overlap-voices-plan.md) · [voice check](../../experiments/coda_overlap_voices.py) · [bout correction](../../experiments/coda_overlap_bouts.py) · [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) · [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) · related work: [Schulz et al. 2008](../../SOURCES.md#s13-schulz-overlap), [#124](https://github.com/DenisSergeevitch/whales2human/pull/124), [#129](https://github.com/DenisSergeevitch/whales2human/pull/129)

## Correction: the null spread codas across hour-long silences

The frozen null rotates B's codas anywhere within a recording unit (`REC`). Most units last one to three minutes. A few do not.

- S01 `sw061b003` spans 6,761 s with a 2,502 s silence.
- S01 `sw100b003` spans 775 s.
- In the [S19A](../../SOURCES.md#s19a-retagged-deployment) table, `sw061b00` merges three S01 units over 10,515 s.

Rotating across those silences moves B's codas away from A's bouts. That makes the expected count too low and the ratio too high. A blind reimplementation of the voice check found the S19A unit. An adversarial review found the S01 ones.

[`coda_overlap_bouts.py`](../../experiments/coda_overlap_bouts.py) splits every unit into bouts wherever consecutive starts are more than 30 s apart, then runs the frozen rotation inside each bout. This correction was written after scoring. Splitting at 60 s gives the same picture.

| Rotation null | Before A | **During A** | **After A** |
| --- | ---: | ---: | ---: |
| S01, 7 development dates, frozen (whole unit) | 651 vs 361.6 (1.80) | 663 vs 374.6 (1.77) | 255 vs 362.5 (0.70) |
| S01, 7 development dates, within bouts | 651 vs 464.7 (1.40) | **663 vs 477.8 (1.39)** | **255 vs 463.9 (0.55)** |
| S01, 6 later dates, within bouts | 107 vs 60.5 (1.77) | 109 vs 63.9 (1.71) | 41 vs 60.8 (0.67) |

All have p ≤ .03. The sections below keep the original frozen numbers for the record. Read them as superseded by this table.

## Check with voices separated by inter-pulse interval (S19A)

**Question.** [#129](https://github.com/DenisSergeevitch/whales2human/pull/129) showed that roles allocated by timing can produce 1.77 from independent starts. Does the excess survive when the two voices differ by something other than timing?

[Assayag et al. 2026](../../SOURCES.md#s19a-retagged-deployment) re-annotated the same DSWP tag recordings. Their table adds each click's inter-pulse interval (IPI), a body-size marker measured from the click itself. We froze a [plan](../../experiments/coda-overlap-voices-plan.md) (commit `383f34e`) before computing any cross-voice timing in S19A.

**Definitions.**

- **Wearer:** a `Focal` coda whose median IPI is within 0.10 ms of the tag's wearer signature.
- **Two-voice other:** a `Focal = 0` coda whose IPI differs from that signature by more than 0.10 ms.

This is the same set of codas, so it is a re-annotation check, not a replication. Only 2016-04-12 (sw103a) is new to T-104.

| Development dates, both directions pooled | During | After | Rule |
| --- | ---: | ---: | --- |
| Frozen rule (whole-unit rotation) | 293 vs 158.2 (1.85; dates 1.38–2.24) | 112 vs 154.5 (0.73) | passes, but inflated by `sw061b00` |
| Within bouts (post hoc) | **293 vs 214.6 (1.37; dates 1.27–1.58)** | **112 vs 208.7 (0.54)** | just above the 1.30 bar |
| Within bouts, steady click IPI only (MAD ≤ 0.02 ms) | 143 vs 115.1 (1.24; dates 1.07–1.52) | 55 vs 112.4 (0.49) | below the bar: inconclusive |
| Within bouts, same-size "other" (IPI within 0.10 ms) | 189 vs 104.6 (1.81; dates 0.79–1.96) | 36 vs 102.5 (0.35) | — |
| 2016-04-12 alone, two-voice, within bouts | 9 vs 7.6 (1.19, p = .69) | 0 vs 7.0 | not replicated (low power) |

**Independent check.** A second agent implemented the plan from its text alone. It got 294 vs 159.87 (1.84). The one-pair difference comes from IPI cells beyond the click count. It also found the merged unit.

An adversarial reviewer then reran the score under further post hoc nulls, all within bouts (1.30–1.45), and under combined filters. Steady IPI plus T-104's near-duplicate filter gave **115 vs 106.4 (1.08, p = .39)**. That is one of many variants tried after seeing the data, so it is a pointer, not a verdict.

**What weakens "voices assigned without timing".**

- **The wearer flag is not independent.** In S19A, `Focal = 1` exactly when the role is 1 (1,423/1,423). The S19A role equals the S01 role on 3,736 of 3,747 joined codas. Only the IPI is new.
- **IPI depends on overlap.** "Other" codas that overlap a wearer coda sit closer to the wearer's IPI: median distance 0.17 vs 0.28 ms. Their click IPIs are also less steady (45% vs 37% with MAD > 0.02 ms). Overlapping clicks may blend the two whales' pulses, or wearer clicks may be credited to the other whale.
- **No T-104 pair is the wearer counted twice.** Joining S01 to S19A by tag and start time (2,303 of 2,332 development codas within 5 ms) classifies 653 of T-104's 663 overlap pairs:
  - 293 are wearer vs an IPI-distinct whale;
  - 184 are wearer vs a same-size whale;
  - 163 are between two non-wearers;
  - 0 are wearer vs wearer.

**What holds.** In every table, null and filter, B starts less often in the coda-length after A's coda ends: about 0.5 on the development dates. On the later dates the same window gives 0.67 in S01 and 0.87 (not significant) for S19A two-voice pairs. This matches the 0.25–2 s reply dip that [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) reports on tags. The "before" and "during" excesses are one overlap seen from two sides: "before" for A→B is "during" for B→A. They are not two separate findings.

## What we measured (original frozen analysis)

For every coda of role A, we took its length `d`. A typical coda lasts about 1 s. We counted role B's coda starts in three windows of that same length:

- **before:** the `d` seconds before A's first click
- **during:** from A's first click to A's last click
- **after:** the `d` seconds after A's last click

The expected count comes from rotating all of B's codas by a random shift within the same dialogue segment, wrapping round at the end. This keeps both whales' own rhythms and the session. It breaks only the alignment between them. One tag per date. Each role pair is counted in both directions.

## Result: the frozen rule, scored once

| Dates | Before | **During** | After | During: dates above 1 | Rule |
| --- | ---: | ---: | ---: | ---: | --- |
| 7 development | 651 vs 361.6 (1.80) | **663 vs 374.6 (1.77, p = .001)** | 255 vs 362.5 (0.70) | 6 of 7 | chorus candidate |
| 6 later | 107 vs 53.0 (2.02) | **109 vs 55.9 (1.95, p = .001)** | 41 vs 53.9 (0.76) | 4 of 4 eligible | excess confirmed |

The plan predicted a *deficit*, meaning turn-taking. That prediction failed.

Under the frozen rule, the later dates confirmed the excess. They are not new encounters. Other questions used them in [F04](../failed/dive-state.md) and in many PRs, but this statistic had never been computed on them.

- **Alternate tag on multi-tag dates:** 110 vs 70.8 during (1.55).
- **Dropping any one development date:** the ratio during A's coda stays between 1.40 and 1.84. The lowest, 1.40, is without 2 March 2015, which supplies 372 of the 663 starts.
- **Pairs without the tag wearer** (roles 2 and up only): 166 vs 100.0 (1.66), so the effect does not depend on the wearer. Masking by the loud wearer could only *hide* overlapping starts. If masking matters, the true excess is larger.
- **No end-locking:** B's start delay has a slope of −0.10 against A's coda length, inside the null band [−0.16, 0.39] (n = 1,805). A whale that heard the whole coda and then replied would give a slope near 1.

**Independent check.** A separate agent reimplemented the plan from its text alone, without seeing the scorer. It matched every observed count: 651/663/255 and 107/109/41, and 402 and 72 pairs. Its expected values differed only by random-draw noise, for example 373.7 vs 374.6.

## Post hoc: is it duplicate marks or echoes?

The before and during windows show the same excess. That is the pattern one coda would leave if it were marked under two roles a few milliseconds apart. Sample rows: in row 33 versus row 34 (sw061b001_124), role 2 starts 36 ms after role 1. Its third gap, 311 ms, roughly equals role 1's last two gaps added together (167 + 149 ms). That looks like the same coda with one click missed.

Most overlaps are not like this. Of the 621 overlapping pairs on the development dates, 559 have gaps differing by more than 30 ms. Their starts are mostly 0.1–0.7 s apart. These checks were written after we saw the result.

| After dropping B codas that start within 100 ms of an A coda, or copy its gaps within 30 ms | Development | Later |
| --- | ---: | ---: |
| During, rotation null | 534 vs 342.2 (1.56, p = .001) | 55 vs 42.6 (1.29, p = .09) |
| During, local shift of 2–10 s (keeps the activity bout) | 517 vs 382.7 (1.35, p = .001) | 51 vs 38.3 (1.33, p = .08) |
| During, local shift of 2–30 s | 517 vs 351.2 (1.47, p = .001) | 51 vs 32.0 (1.59, p = .002) |
| After, rotation null | 253 vs 331.4 (0.76) | 38 vs 40.9 (0.93) |

The local nulls draw one shift per B role per recording, as the frozen null does. An earlier version drew one per A→B pair, which made the null slightly too narrow. @RenatBogdanov found this in review. The correction changed no verdict.

**What survives the duplicate filter.** On the development dates the excess is robust. On the later dates it keeps the same direction but no longer passes p ≤ .05 under the planned null. A good part of the later-date excess came from near-identical marks.

The dip after A's coda ends holds on the development dates only.

## Why the 2023 birth encounter cannot test this

The obvious independent check is [S05](../../SOURCES.md#s05-birth-encounter): a different encounter, annotated by a different team. It cannot be used, for two reasons.

- Its codas came from an automated annotator that works on 7-second buffers of a single omnidirectional hydrophone.
- The annotator's authors write that *"no classifier is currently proposed to distinguish between codas of individual whales"* ([Gubnitsky et al. 2025](https://doi.org/10.1038/s41598-025-97009-z), the S04 paper).

The `SegmentWhale` column behaves like an order count within such a segment. It is not a voice. In all 17 files, **every** coda labelled *k* > 1 has a label *k* − 1 coda in the preceding 7 s. That holds for 1,266/1,266 label-2 codas and 1,762/1,762 overall. A whale identity would not give 100%.

Label 2 therefore exists only when it overlaps or closely follows label 1. Any cross-label timing in S05 is built in by the labelling, whether it points to an excess, a deficit or a turn. We did not run the overlap test there.

Several open PRs use S05 labels as "local roles" or "local tracks" in cross-voice tests: #22, #38 and #42. Their S05 transfers should be re-read with this in mind.

```sh
python3 -I experiments/s05_labels.py "$D/S05/Haifa_annotations.csv"
```

## What this means, and what it cannot show

The end of A's coda predicts that B will **not** start for about another coda-length. The start of A's coda goes with a modest excess of B starts around it, about 1.4 under a bout-preserving null. We cannot yet tell whether that is two whales starting together or one sound split between two labels.

This fits [Schulz et al. 2008](../../SOURCES.md#s13-schulz-overlap), who report that codas fall within 2 s of another whale's coda more often than chance. It also fits [W03](../../discoveries/paired-starts.md), where a second voice started before the first voice's second click, and [#124](https://github.com/DenisSergeevitch/whales2human/pull/124)'s reply dip.

**Limits:**

- Roles are local labels assigned after the fact. The S19A wearer flag is the same label.
- IPI separates whales only by body size. It is less reliable exactly where codas overlap.
- Annotators may look harder near a coda they have already marked. S01 contains selected dialogue segments.
- Shared events (both whales reacting to the same thing) are not excluded.
- 2015-03-02 supplies about half of all overlaps.
- S19A re-annotates the S01 recordings. The one new date has 9 overlaps.

None of this shows intent, a reply or a meaning. It is a timing association in one set of recordings.

**Next decisive test.** Separate voices with two tags, so that each wearer is identified on its own tag, and score within bouts.

S19A has four dates where this is possible. Codas heard on both tags sit at a constant clock offset:

- sw119a/b: 73 of 75 matches within 1 s of −1,870.16 s;
- sw078a/c: 9 of 9 at −2,466.84 s;
- sw090a/b: 176 of 179 at −1,449.72 s;
- sw091a/b: 60 of 88 at −2,000.20 s.

That gives only a few dozen expected overlaps. A frozen plan should state its power. Truly new encounters (CETI 2023+) with two tags or an array would be better.

If wearer-B starts fall inside wearer-A codas at about 1.4 within bouts, the chorus explanation stands. If they do not, the excess was annotation. In either case, the deficit after A ends should hold.

## Reproduce

```sh
python3 -I experiments/coda_overlap.py "$D/S01/sperm-whale-dialogues.csv"          # frozen rule, about 10 s
python3 -I experiments/coda_overlap_posthoc.py "$D/S01/sperm-whale-dialogues.csv"  # post hoc filter and local nulls, about 20 s
S19A="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/coda_overlap_voices.py "$S19A" --dialogues "$D/S01/sperm-whale-dialogues.csv"  # frozen voice check, about 8 s
python3 -I experiments/coda_overlap_voices_posthoc.py "$S19A"  # post hoc local shifts (no wrap; superseded by bouts), about 20 s
python3 -I experiments/coda_overlap_bouts.py "$D/S01/sperm-whale-dialogues.csv" "$S19A"  # bout correction, about 25 s
```

**Correction after the plan.** The plan's year rule ("1xx = 2014") mislabelled four later tags (100, 115, 133, 134) as 2014. The scorer now treats only tags 106, 114 and 119 as 2014. This changes the printed dates only. The split between development and later dates, and every count, are unchanged.
