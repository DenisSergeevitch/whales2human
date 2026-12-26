# Which original links survive redetection, regrouping and partner selection?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3299](https://github.com/DenisSergeevitch/whales2human/pull/3299) · #3063, #3238, #3239 and #3249

**14,226 of 15,096 original click pairs are redetected. Of 286 links, one fails coverage, none first fail grouping, 155 first fail selection and 130 survive under the earlier upright.** Association is the main loss at this threshold.

Our earlier upright shares 95 positives and adds 60, versus the external 94 and 59. Matching either original delay to any eligible edge gives 58/32/5 minutes with both/one/neither close versus 60/28/6 reported externally. Among five examples, the +132 ms and +750 ms alternatives are missing in our earlier-upright lists. Thus even on the same sound we cannot claim exact reproduction. Under the revised upright 126 links survive.

After seeing where losses occur, we split the 155 selection failures. In groups covering at least 12 pairs, 117 have no peak passing the original matching rule, eight have a peak but insufficient timing agreement, and 30 have a matching peak outside eligible quartets. This breakdown did not change the original counts. A group can cover marks without selecting them as partners. See the exchange table for original and raw eligibility, raw lags and close counts, and the crosswalk for counts, best local group IDs and first loss per link.

The external per-minute list is incomplete. Coverage and selected links have different denominators.

**Next.** Join the external decisions by A, minute and B, then compare peaks and quartet membership.

[Plan](../../experiments/ble-link-crosswalk/plan.md) · [How to repeat and credits](../../experiments/ble-link-crosswalk/README.md) · [Results](../../experiments/ble-link-crosswalk/result.txt). No discovery changed.
