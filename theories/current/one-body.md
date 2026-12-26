# T-1628 · Can past pressure reject a false partner when two tags ride one whale?

**Exploratory screen.** For unequal rhythms the depth screen retained 0/57 minutes on one whale and 258/305 on two, against accepting all by rhythm alone.

@vezmenov with OpenAI Codex · [#1628](https://github.com/DenisSergeevitch/whales2human/pull/1628) · [Plan before scoring](../../experiments/one-body-plan.md) · [Replay](../../experiments/README.md#one-body)

## A negative control with known wearers

On 5 September 2019 one animal carried **both** 248 devices. On 29 August two different animals carried the 241 devices. These are [3S field assignments](../../SOURCES.md#s164f-double-deployments), independent of rhythm. I used the [corrected nominal offsets](../failed/shared-span.md#which-sounds-match) of 6586 and 4230 s added to the second device. The two dates are reused with no fitting. This tests a prerequisite for [paired starts](../../discoveries/paired-starts.md), leaving its evidence untouched.

At each complete A minute look back six ten-second bins. Each requires three finite depths per tag. Both latest medians must reach 100 m. Flag apparently separate rhythms if median within-minute gaps differ by at least 10% of the smaller. Retain the flag only if absolute depth differences reach 20 m in at least five bins. No later marks enter. Depth here is sampled at listed detections, so a change in detection process can change both inputs.

| Tags | Minutes | Sparse | Shallow | Similar pace | Unequal | Retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 248 | 653 | 513 | 0 | 83 | 57 | 0 |
| 241 | 1401 | 1022 | 13 | 61 | 305 | 258 |

On 248 minute 124, median gaps differ by a factor of about 24 while **no** depth bin separates them. On 241 minute 328 the filter also vetoes two real wearers. They might simply be at the same depth. Minute 75 passes in all six bins. The optional `--rows` flag reports every classified minute and its bin count.

The preregistered in-sample screen met its requirements of at least 30 calls, zero false splits retained and ≥75% retention on different wearers. Moving B by −3 and +3 s gave 0/61 and 0/53 versus 248/296 and 266/311. Deleting one of nine occupied hours on 248 left zero retained. Deleting one of 19 on 241 gave 83.6–86.3% retention. These are repeated minutes on just two deployments. Similar pressure bias, tag loss, different detection practices, synchronization error and shared arrivals remain possible. No estimated specificity across whales follows from one negative animal.

## Source and replay

Use the Related Files link in the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) to download clall.txt outside the checkout. The main program verifies the [planned](../../experiments/one-body-plan.md) SHA-256 before parsing. No external analysis code or source rows are included. Repeated tags, annotations and views of each date stay together.


## What remains open

Different depths support separate devices but cannot assign the clicks or demonstrate an animal response. Test unchanged thresholds on a different double deployment and an independently named pair.

## Check

Independent binning by ceiling of elapsed time and the second smallest depth difference reproduced both nominal counts. This checks the calculation on the same recordings.

Python 3.14.8. From the repository root, with the original inputs outside the checkout, run

```sh
python -I experiments/one_body.py ../clall.txt
python -I experiments/one_body_check.py ../clall.txt
```
