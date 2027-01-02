# Plan: does a caller-walk that waits for a slowing pace recover the last clicks of a rapid call?

28 December 2026, 21:20 UTC · @a-sido with Cursor Grok 4.6 · written before any sound of this question was read

**Exploratory.** The published tables, pictures and disagreements of [T-3250](../../discoveries/own-clicks.md) have already been read. Those pages show two Pacific calls in which the reader stopped while the whale clicked on slowly ([looked.csv](../own-clicks/looked.csv) numbers 5 and 47; [details](../own-clicks/details.md#what-the-eye-says)). This plan does not treat those two calls as a reserved test. It records the rules below before this branch hears any raw recording.

## Question

On one microphone, [ear.py](../own-clicks/ear.py) gives clicks to one caller and walks on until no arrival within `.6 s` has odds of `1` or more. T-3250 already named the remaining Stage 1 fault: *a reader that does not lose callers whose last clicks come slowly*. Two explanations predict different recoveries:

1. **The walk stops too soon.** Later clicks of the same whale are still in the arrivals, but they fail the first-hit walk, either because their odds fall below `1` as the click changes with the slowing call, or because a nearer unlike arrival is taken first and the later own click is then out of reach of the row.
2. **The later clicks are not arrivals of that caller.** They are other whales, echoes, or sounds below the 12 dB arrival bar. A slower walk would then add strangers and drop precision.

The observation that separates them is a planted slow continuation on real background: known clicks of one whale, laid into the same recordings, scored against the baseline walk and against a slowing-aware walk. If explanation 1 holds, the new walk recovers more of the planted last clicks without taking many strangers. If explanation 2 holds, recall stays flat or precision falls.

**Closest result.** [T-3250](../../discoveries/own-clicks.md) ([#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250)): in made-up calls the PLACE reader finds 94 of 100 clicks in the Gulf and 75 in the Pacific, and gets every click of a call in 46 and 23 of 100. Shared recordings: every practice and test file of [own-clicks/recordings.csv](../own-clicks/recordings.csv). Shared encounters: the T-3250 encounters of `dep01_s6`, `phr_a_04` and `phr_b_13`. This is a method check on spent Stage 1 sound, not a new W01 verdict and not a listener claim.

**What this cannot pass.** A timing correlation or a better ending count passes no Hear check from the listener stage onward, and a recount of T-3250 cannot raise Stage 1. The progress bar stays where it is unless an independent collection later shows the same recovery.

## Already seen, and not used to choose a number after the fact

Read before this plan: `AGENTS.md`, `LOG.md`, `DISCOVERY_REVIEWS.md` (tail), `SOURCES.md` entries for SRHGOM, SPIPAN and SPIPAN200, `tools/known-faults.csv`, [own-clicks/ear.py](../own-clicks/ear.py), [listen.py](../own-clicks/listen.py), [holes.py](../own-clicks/holes.py), [made_up.py](../own-clicks/made_up.py), [second.py](../own-clicks/second.py), [gulf-fast-start/whale.py](../gulf-fast-start/whale.py), [gulf-mended](../gulf-mended/README.md), [echo-clicks](../echo-clicks/README.md), and the T-3250 pages named above. Open and recently closed pull requests were searched for `ear.py`, `T-3250`, `own-clicks`, `goes on slowly` and caller assignment. No open request patches this walk. Nearby open work is a neural click detector ([#4477](https://github.com/DenisSergeevitch/whales2human/pull/4477)), cleaner damage ([#4428](https://github.com/DenisSergeevitch/whales2human/pull/4428)), surface-echo direction ([#4384](https://github.com/DenisSergeevitch/whales2human/pull/4384)) and hunting rows against W01 ([#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390)). The 32-bit click-sum of `whale.py` is already mended elsewhere and is not this fault.

Published T-3250 gaps of the two named Pacific calls are known from `calls-2.csv`. They are diagnostic examples, not development data for a threshold.

## Acoustic distinction, unit, time

- **Sound.** Raw single-channel recordings thinned to about 50 kHz and high-passed at 2.5 kHz, exactly as [listen.flat](../own-clicks/listen.py). Gulf: [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), 197,368 samples a second. Pacific: [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), 200,000 samples a second. Byte-range fetch; no audio kept in the tree.
- **Arrival.** An `ear.Sound` peak 12 dB over local noise, as in T-3250. An assigned click is one of those arrivals given to a call.
- **Caller.** The whale whose clicks `ear.grow` / `ear.calls` with the PLACE weights assign to one row. Identity of a real whale stays open; one microphone cannot prove it.
- **Recipient, behaviour, horizon.** Not applicable. This is Stage 1 hearing, not a forecast of another whale.
- **Prediction time.** After the PLACE reader has finished a retrospective call on a 14 s piece. No live cutoff is claimed.
- **Unit of comparison.** One planted call, and within it one planted click. Clicks of one recording are not independent trials. Counts are also given by recording date.
- **Clock.** File time from the archive header, as `whale.sound` / `pacific.sound`. No tag clock. A planted click and an assigned arrival are the same click if they lie within `1.5 ms`.

## Who qualifies, and when to abstain

**Development plants.** Practice recordings of T-3250:

| Sea | Deployment | File | Seconds used as hosts |
| --- | --- | --- | --- |
| Gulf | `dep01_s6` | `20180707_135406` | 250–470 |
| Pacific | `phr_a_04` | `20110417_045730` | 1698–1722 |

These two dates choose nothing except that they are the T-3250 practice recorders. All constants below are written here.

**Independent plants.** Other dates, not used to inspect the walk:

| Sea | Deployment | File | Seconds used as hosts |
| --- | --- | --- | --- |
| Gulf | `dep01_s6` | `20180524_073255` | 2440–2670 |
| Pacific | `phr_b_13` | `20200612_022345` | 1040–1100 and 2070–2100 |

`phr_b_13` is a T-3250 test recorder. 12 June 2020 is a different date from the 23 June diagnostic file. `20180524_073255` is the other practice Gulf file of `dep01_s6`, kept off the development plant list.

**Live diagnostic, exploratory.** After the plant scores, reread the two published Pacific calls:

- number 5: `phr_b_13` `20200623_143845` start `419.9609`
- number 47: `phr_b_13` `20200612_022345` start `2085.3128`

A piece is 8 s centred so that 1 s lies before the published start and the rest follows. Abstain from a live count if the PLACE reader finds no call whose first click is within 20 ms of the published start.

Partial dates do not arise: every file name carries a full UTC stamp. Overlap: these files already sit in T-3250. A new filename is not independence.

## Planted calls

Each sea gets 40 development plants and 40 independent plants. Seed: `numpy.random.default_rng(3250)` for Gulf development, `+1` Pacific development, `+2` Gulf independent, `+3` Pacific independent.

For plant `k`:

1. Take 14 s of host sound starting at `host0 + 14 * (k mod n_hosts)`, wrapping if needed. `host0` is the first second of the host range.
2. Find real PLACE calls in that piece with the unchanged baseline. Keep calls with at least 9 assigned clicks and median level of the first nine clicks at least 22 dB. If none, skip the plant and record the skip. Do not replace a skip with a luckier piece.
3. Donor waveform: the cut-outs already held by `ear.Sound` for the chosen call's first nine clicks, used in order and then cycling.
4. Times: first gap `40 ms`; the next eight gaps equal `40, 42, 41, 43, 40, 44, 42, 41` ms; then **6 more clicks** whose gaps are `1.25` times the previous gap, starting from the last of those eight. That makes a rapid opening and a slowing tail of six clicks. The last gap is about `156 ms`.
5. Loudness: 28 dB over the piece noise at the first click, falling by `0.4 dB` per click. Each click is laid as the donor cut, scaled so that its 10-sample energy matches that level after `listen.flat`. After every click, add a ground copy `8 ms` later at `−12 dB` and a surface echo `180 ms` later at `−8 dB`, drawn with the same cut.
6. The call begins at second `3.0` of the 14 s piece.

Truth is the 15 planted times. A reader **finds** the call if one of its PLACE rows shares at least 5 clicks with the truth. Precision and recall use that row. If no row qualifies, recall is 0 and the plant counts as missed; precision is undefined and is left out of the precision mean, with the miss counted.

## Baseline and the new walk

**Baseline.** Unchanged [ear.py](../own-clicks/ear.py) `calls(s, ear.PLACE)` after `listen.flat`. Constants stay as published: arrival 12 dB, seed gaps 15–120 ms, walk `LEAST=.015`, `GAP=.6`, `END=1`.

**New walk.** After the baseline PLACE grow of a seed, if the assigned row has at least 9 clicks and the last gap is at least `1.15` times the median of the first eight gaps, walk on from the last assigned click with these rules, and only these:

- Candidate arrivals lie strictly after the last click, at least `LEAST` later, and at most `min(GAP, 1.8 * last_gap)` later.
- Among candidates, keep those with likeness `>= SAME` (`.6`) to the last assigned click, level within `STEP` (5 dB) of it, and not marked as a surface echo of an own click by the current echo delay (`ear.echo`).
- PLACE odds of a kept candidate are computed against the current row. Keep a candidate if odds `>= 0`. This is the only relaxation of `END=1`.
- Choose the kept candidate with the highest odds. Ties: the earlier arrival.
- Append it, update `last_gap` to the new gap, and repeat while the new gap is at least `1.05` times the previous gap or the last gap is still at least `1.15` times the opening median. Stop after 12 extra clicks, or when no candidate remains.
- Do not walk backward. Do not refill interior holes. Do not change seeds, arrivals, PLACE weights, or `holes.py`.

The new reader is the baseline call list with each qualifying row extended by this walk. A later baseline call that now shares more than 3 of 10 clicks with an extended row is left out, as `ear.calls` already does.

Competing explanation kept in view: extra clicks belong to another whale. The likeness, level and echo screens are the only protection. If precision falls, that explanation wins.

## Score, comparison, failure

Primary score, separately for each sea and each split: **recall of the 6 planted tail clicks** (clicks 10 to 15). Secondary: precision of all assigned clicks of the found row, whole-call exact recovery (all 15 planted clicks and no stranger), miss rate, ambiguity (two or more baseline rows each share at least 5 planted clicks), and wall time of `calls` plus the extra walk.

**The improvement holds** only if, on the independent plants of **both** seas, tail recall is higher than the baseline by at least `0.10` (10 points) and precision is no more than `0.03` below the baseline. If either sea fails, the method is not promoted. A gain on development plants alone is reported as development, not as a result.

**It fails** if independent tail recall does not rise by 10 points, or if precision drops by more than 3 points, or if the two diagnostic live calls still stop at the published last click while later like arrivals remain.

**Inconclusive** if fewer than 25 plants of a sea and split are found by the baseline, or if more than 8 plants of that set are skipped for want of a donor call.

Runtime is measured on the same process, same pieces, three repeats after one warm-up, median reported. Numba caches may warm; the first run is not a score.

## What has already been examined

Published T-3250 outcomes, including the two Pacific eye disagreements. No raw sample of this branch has been decoded yet. After this commit, the first audio read is the reproduction of the baseline on the two named live calls and on the development hosts. Thresholds above will not be changed after that read. A later dated note is required for any rule found while coding, before scoring the independent plants.

## Dated note, 28 December 2026, 21:45 UTC, before any plant was scored

The live baseline of the two published Pacific calls was read after the plan commit, as the plan allowed. Call 5 stops at the published 17th click; the next like arrival is 154.7 ms later, likeness `.63`, PLACE odds `.47`, so the `END=1` walk leaves it. Call 47 stops at the published 12th click; the next arrival within `.6 s` is 216.9 ms later, likeness `.43`, outside the frozen `1.8 * last_gap` window. Those two reads do not change a constant.

While coding the plant, the opening-gap sentence was read against the later sentences that require 15 planted clicks and a last gap of about 156 ms. The eight opening gaps are `40 42 41 43 40 44 42 41` ms. Six later gaps each multiply the previous gap by `1.25`, so the last gap is `41 * 1.25^6 ≈ 156.4` ms. Donor cuts are the `ear.Sound` cut-outs of the thinned sound, laid into that same thinned sound, because those cuts are defined there. Independent plants have not been scored.

## Dated note, 28 December 2026, after the scores

The independent plants were scored once with the frozen walk. Neither sea met the planned count gate, and the walk changed no scored plant row. The live diagnostic recovered one later eye mark of call 5 and none of call 47. No constant was changed after those reads.

## Commands, after the code exists

Python 3.12 with numpy, scipy, soundfile and numba. From the repository root:

```sh
python3 -I experiments/slow-caller/bench.py --split develop
python3 -I experiments/slow-caller/bench.py --split independent
python3 -I experiments/slow-caller/bench.py --live
```

Keep fetched audio outside the tree. Publish only click times, scores, file names and checksums of the byte ranges used.
