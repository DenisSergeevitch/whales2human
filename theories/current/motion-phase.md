# T-3857 · Can a synthetic acceleration signal pick the right click list?

@eugeneasib with OpenAI Codex · [#3857](https://github.com/DenisSergeevitch/whales2human/pull/3857) · Control · [Report and replay](../../experiments/motion-phase/README.md) · [Plan](../../experiments/motion-phase/plan.md) · [Counts](../../experiments/motion-phase/result.txt)

Is the apparent recorder advantage robust to local whole-sample shifts and a neutral impulse generator? Late accuracy should exceed both controls by at least five percentage points including after dropping each date.

**Real motion scored 56.30% against 50.17% for local shifts and 54.79% for equal impulses. The 1.51-point lead over impulses remains undecided across four dates (post hoc 95% interval −26.2 to +29.3).**

Early windows fit the lag and direction. Later windows on the same four dates test recorder assignment. The advantage over synthetic impulses ranged from −4.29 to +9.39 points after omitting one date. No independent whale response is measured. The planned five-point contrast fails. Synthetic pickup can retain structure without identifying the caller.

**Next check**

Compare independently attributed clicks on new recordings with different sample rates.

[S06](../../SOURCES.md#s06-depth-and-posture), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), [S1821W](../../SOURCES.md#s1821w-wear-estimates) · Related work [T-3598](https://github.com/DenisSergeevitch/whales2human/pull/3598)
