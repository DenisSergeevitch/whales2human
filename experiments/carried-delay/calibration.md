# Calibration and decision before transfer

25 December 2026. Plan 8286d0bb3 and first implementation 33bd85c2d. Only six development dates scored. The other S429C years and S1767C are still unscored. Python 3.12.10, NumPy 2.5.3. The scoring file now stores these exact cost thresholds and checks them in development mode.

| Position | Grid | One gap | Span | Pair |
| --- | ---: | ---: | ---: | ---: |
| 4 | .065691531 | .093219399 | .051342550 | .143993093 |
| 1 | .222026849 | .101244459 | .050726216 | .145768011 |
| 8 | .047101277 | .096029281 | .053132107 | .145076737 |
| Search | .028251388 | .014627007 | .006778126 | .060742288 |

At position four the pair recovered .83219, worst control .06798. One gap recovered .80472 but scored exactly the same on the one-mark and slower controls. The span scored .32056 net against .76421 for the pair. Searching all eight positions correctly located .53656 of steps with the pair. Apply the unchanged decision to transfer. There is no decision on natural responses.

## One additional question raised by the development data

On the six development dates the 1,364 natural late first gaps were followed by intervals predicted better on average by repeating the long gap (.17333 error) than by returning to the old period (.25852). The Azores date went the other way. An underestimate of the old period or differences between series could favor repeating at any later mark.

Before opening transfer, compare those same two forecasts for **the very next gap and a more distant one on the same stretch**. This is a secondary contrast, separate from the planted tests. Use every selected history with ten future marks and a first gap g1 in [1.15m,1.35m]. For each of gaps 2, 3, 4 and 8 count both losses on the very same histories. Give gap i the value min(1,|gi/m−1|) minus min(1,|gi/m−g1/m|). Positive favors repeating g1. Compare gap 2 minus gap 8. Under exchangeable future gaps an error in m alone gives no systematic difference. A local trend or a detection change could do so.

A short-lived advantage needs positive mean at gap 2, a drop of at least .02 period from gap 2 to 8, positive lower 95% paired year bootstrap bounds for both means (gap 2 and drop, same draw specification as primary), and both means positive outside. Require at least 8 years with 20 qualifying histories and 20 outside, otherwise leave open. Show the intervening horizons and the steady subset as diagnostics. In a sequence with a pause or burst this measures future listed gaps, not necessarily the same hunting state. Nothing here establishes why a mark was late.
