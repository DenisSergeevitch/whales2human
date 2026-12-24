# Gate: can the public Watkins Dominica audio test W01 against counting and annotator cuts?

This is the rule our second gate applied. It was fixed at the end of the first gate (2026-12-22, about 11:50 UTC), before the second gate built its separator or counted any opening on a scoring date with it (from 12:33 UTC). It was written in our working notes and is copied here after the measurement. The commit order cannot prove the freeze. The [result](README.md#blindness-log) reports what was seen before it.

## The test the gate protects

[W01](../../discoveries/closing.md) succeeds on annotation tables. The maintainer's [review of the progress bar](../../DISCOVERY_REVIEWS.md) names two rivals for that success: counting, and call boundaries drawn by annotators. A test on new audio rules out both only if:

- **Counting cannot produce it.** Score only forecasts issued at click 12 or later, against W01's matched peers (same date, same issue click, elapsed time within 100 ms, pace within 10 ms, not yet crossed).
- **The cut cannot produce it.** Calls are cut by a frozen automatic rule on separated single sources. On four-channel cuts, a train is the clicks of one delay-defined source and ends after at least 0.6 s of silence from that source. The 100 ms gap is never a boundary.

That test would pass with at least 20 matched forecasts at click 12 or later on at least 4 dates, O − E ≥ max(3, 0.15 n), O − E > 0 without the strongest date, and more dates with O > E than with O < E, at both time bases (below). With fewer than 20 it is an evidence gap. It was never frozen or run, because the gate failed.

## Split

- **Development:** 2 April 1990 and 14 October 1990. They were already development dates in [#456](https://github.com/DenisSergeevitch/whales2human/pull/456) and [#63](https://github.com/DenisSergeevitch/whales2human/pull/63).
- **Scoring:** 20 and 21 March 1984, 15, 19 and 22 October 1990, and 27 April 1995. Our probes had already looked at 15 October 1990 up to click nine.

## What the gate may look at

Clicks one to nine of each train, and nothing after the ninth click: no gap, no 100 ms crossing, no issue click, no forecast and no outcome. Later clicks may only decide where a train ends (0.6 s of same-source silence).

- **Eligible opening:** the W01 opening rule on gaps one to eight.
- **Clean:** no click from another source within 5 ms of the span of clicks one to nine.
- **Projection:** matched forecasts at click 12 or later ≈ clean eligible openings × 51/115. That is the S01 Dominica ratio: 51 matched forecasts at click 12 or later per 115 eligible openings, recounted from the public table.

## Decision

**GO** needs at least **45 clean eligible openings on the scoring dates** (≈ 20 / 0.443), on **at least 4 dates with at least 5 each**, so that same-date peers exist. Only then would the plan above be frozen and scored once.

**NO-GO** otherwise. Report an evidence gap with the counts. Freeze nothing and score nothing.

Before trusting the count, the separator must pass a recovery control on development audio only, and must show at least 25% clean among crude openings on the development dates. The first gate had asked for 80% of known coda clicks re-found. The annotated codas behind that check ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)) could not be fetched by script, so synthetic trains were injected instead (see the result).

## Time base

- Read every cut at its catalogue rate, and check frames against the catalogue duration.
- Count at two time bases: nominal, and corrected by each tape's mains hum. Tapes without stable hum are nominal only.
- Never use S28V timings to set W01's thresholds.

*Note added 2026-12-22 after review; the rule above is unchanged.*
- *Before this rule was written, our first gate had counted openings up to click nine on all six scoring dates (30.1 sampled four-channel minutes, the first tracker): 9 separated eligible openings, 0 clean. Unseparated counts were larger: one channel split at 0.25 s projected about 77 matched forecasts, the reference channel at 0.6 or 0.4 s about 32 on 3 dates. The "clean" and "at least 5 per date" conditions were added then; the pass rule of 20 forecasts on 4 dates and the ratio 51/115 come from our scout. The [result](README.md#blindness-log) lists this.*
- *The rule's "separated single sources" is what excludes single-channel cuts; the result gives callers as the reason.*
- *"Crude openings" (openings found without source separation) was not defined further; the [result](README.md#recovery-control-synthetic-injection) reports the precondition under three readings.*
- *"Catalogue rate" was applied as the channel rate, 40,000 Hz. For 84018007–9 the catalogue gives the four-channel total, while header and length confirm 40 kHz. For Kay-rate cuts the catalogue length is 4/3 of the file; see [Time base](README.md#time-base).*
