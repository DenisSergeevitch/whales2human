# Plan addendum · The May 2018 W03 pair (A6/b6) from the audio

Frozen before any click IPI was measured from the audio. Same question as [w03-voices-plan.md](w03-voices-plan.md), for the third decisive pair, which S22 does not cover.

## Already seen

- While checking the worksheet's layout I printed the first 40 rows of `sw140b_Coda_27.xls`, including its per-coda `IPI [ms]` column.
- Searching the worksheet by timing alone, no two rows start 194.6 ms apart. As W03 says, A6 and b6 come from W03's reconstruction of the audio. Their click times are not published.
- No IPI has been computed for A6 or b6.

## Locate the pair without IPI

1. Read `sw140b_Coda_27.flac` from the [S04](../SOURCES.md#s04-may-recordings) audio folder (60 kHz, mono).
2. Detect clicks: band-pass 2–20 kHz (4th-order Butterworth, zero-phase), take the Hilbert envelope, and keep peaks above 8 × the median envelope that are at least 20 ms apart.
3. Find two five-click trains A and b. Each must meet the W03 split-five rule: gaps 1–2 of 200–320 ms, gaps 3–4 of 100–200 ms, opening pair ≥ 1.4 × closing pair. b must start 194.6 ± 2 ms after A, and A's first gap must be 271.6 ± 2 ms.
4. If exactly one candidate exists, use it. If none or several, abstain and report the candidates.

## Measure IPI

For each click:

- take the band-passed signal from 1 ms before the envelope peak to 12 ms after it;
- compute the autocorrelation of its envelope;
- IPI = lag of the highest autocorrelation peak between 1.5 and 8 ms.

Coda IPI = median over its clicks.

**Positive control.** Apply the same method to every worksheet row whose clicks do not overlap any other row's in time (no click within 20 ms of another row's click). It passes if the absolute difference from the worksheet `IPI [ms]` is at most 0.10 ms for at least 70 % of those rows. If the control fails, the method is not trusted and the May pair stays unresolved.

## Decision

Use the rules of [w03-voices-plan.md](w03-voices-plan.md): distinct if the IPI difference is > 0.10 ms, same if ≤ 0.05 ms, ambiguous between. Echo-like if same voice and every gap within 2 ms. The resolution step is 1/60 ms, about 0.017 ms.

As a check that the tracks are coherent, also report the coda IPIs of all A and b calls W03 lists (A2–A6, b2–b6) wherever step 3 can locate them by their listed lags.
