# Rule · The largest gain a forecast could reach

Written on 2026-12-22, before any of these values was computed. It adds one cell to the [T-1467 sheet](../fair-chance/sheet.md) for the 17 tests that [score.py](../fair-chance/score.py) counts as *had a chance*. The sheet and the codes stay as they are. All 17 outcomes were public. Known beforehand: the value for even-opening, and three published numbers, namely 40.44 ms in dialect-clock, 9 of 56 in fourth-budget and the gain per date in pitch-delay.

## What stays fixed

The cases that were scored, their outcomes and weights, the rival forecast, and the way the page builds, fits, clips and scores its forecast. Only the cue is replaced, by one that knows the answer. The gain is measured against the same rival and averaged in the same way as the comparison coded in T-1467. A page counts only if its script first gives the published headline.

## Two readings

1. **Any cue.** Each case gets the value that helps it most among those the page's form accepts: on or off for a yes/no cue, the page's classes for a class cue, any number for a measured cue whose weight is fitted, the range the page's cue covers if its weight is fixed. A fitted weight is fitted again. This is the main reading.
2. **This cue.** The cue keeps the values it really had on each date. They are dealt to the cases of that date in the best order, for a fitted weight by sorting them against the miss of the rival forecast, in whichever direction gains more. If the update was on in every scored case there is nothing to deal, and it may only help or be left out for a whole date.

The first asks if the form had room for the plausible size. The second asks if a cue that varies as little as this one had room.

## Verdict

- **Keeps its chance:** the largest reachable gain is at least the plausible size of T-1467.
- **No room:** it is smaller. The test then counts as one that could not find the size, like `ceiling = yes` in the sheet.
- **Cannot tell:** the inputs are not at hand and the published numbers leave both open.

With a fitted weight, sorting gives a gain that can be reached and not a proven maximum. It is enough for *keeps*. A shortfall of less than a tenth of the plausible size is then called *cannot tell*. Where only published numbers exist, *no room* needs an upper bound and *keeps* needs a value that is reached.

A gain at the ceiling needs a perfect cue, so the plausible size is also given as a share of it. No limit was fixed for that share.
