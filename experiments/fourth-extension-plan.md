# Can the fourth-click comparison work across openings?

This is a **retrospective record of an exploratory test**. The two working plans were saved locally on 20 December 2026 before their respective scoring runs. This page was written afterwards. The published [W04 results](../discoveries/fourth-click.md) and date totals were already known.

## First plan · 12:35 UTC

At click four, take the third gap divided by the mean of the first two. Call this ratio R. The proposed extension removes both the absolute timing gates and the sharp/mild split. **The smaller R should belong to the longer annotation.** The outcome is whether that same marked sequence reaches click seven. Neither caller identity nor a recipient is required or inferred.

- Use positive, contiguous intervals for calls with at least four clicks. Compare every annotation of seven or more clicks with every four-to-six-click annotation in the same source, date and clan where labeled. Group unknowns separately. Require larger/smaller ≤1.15 for each of the first two gaps. Unmatched calls contribute no score.
- Give a correct ordering one point, a tie half. Average within date and then across dates with pairs. The selection of opposite lengths is retrospective. One half is a symmetry reference. No thresholds or models are learned.
- Score [S01](../SOURCES.md#s01-dominica-dialogues) development and 2005–2012 separately, [S02](../SOURCES.md#s02-pacific-codas) overall and by clan, and [S03](../SOURCES.md#s03-galapagos-codas). On development dates remove both views of potential cross-tag duplicates. Keep a date together. Repertoire composition and annotation practice could produce a local association. Compare raw gap three and the opening mean on the same pairs, resample dates, and omit the largest date.
- A score at or below half defeats the proposed direction for that sample. Treat an interval covering half as inconclusive for a positive result. A single encounter can contradict the observed direction without estimating replication across encounters.

The original source scores were .84390, .66007, .57667 and .72802 respectively. The apparent positive result across collections hid a reversal in Pacific REG (.42176). We then checked a tighter 1.05 match in REG (.44163). The primary rule stayed at 1.15.

## Second plan · 12:47 UTC

Keep R, matching and weighting unchanged. Apply them to the 2016 Dominica rows and the [S05 birth](../SOURCES.md#s05-birth-encounter) separately. Keep all 17 birth segments on one date. Check within-segment pairs and remove segments one at a time. Birth metadata and W01/W04 results were known. Inspect Pacific interval profiles and type contributions after scoring. The full type and later gaps are descriptive only.

**Corrections and prior exposure**

- The initial 2016 calculation gave 158/179 pooled credits and .86364 with equal date weights. Normalize day-first dates with both slashes and hyphens. Three dates overlap the [F04 test](../theories/failed/dive-state.md). All 283 comparable dialogue rows of 4–10 clicks have a same-date counterpart of equal length within 2 ms on every gap. April 24 (sw115), May 12 (sw133) and May 13 (sw134) contributed 38, 205 and 40 such rows respectively. Only May 12 had pairs among these three, supplying 102/102 wins. **Exclude all three dates from scoring.** April 12 alone gives 56/77 on two long calls. No 2016 result is independent confirmation.
- The first Pacific calculation grouped SH records labeled only `1992` as a date. Excluding the 36 rows removes 13 otherwise eligible calls and six pairs worth three credits. This changes 189 groups to 188 informative dates (.57708), and six named non-REG clans from .63647 across 121 groups to .63760 across 120 dates. REG is unchanged.
- The [final replay](fourth_extension.py) adds all-date omissions, one vote per call on either side, quality exclusions, paired date intervals and comparisons inside the existing W04 gates. These are sensitivity checks after seeing outcomes. No later comparison replaces the failed primary rule.

[Result and limitations](../theories/failed/fourth-click-universal.md) · [Replay](README.md#fourth-click-extension)
