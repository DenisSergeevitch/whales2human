# T02 · Does a mismatch predict how much the next opening changes?

**Retire this forecast.** Adding the other role's first interval raised
equal-date mean absolute error from 40.46 to 42.53 ms. Recovering usable
parts of five excluded recordings left the same verdict. On a separate
date the rule also lost, with only eight cases in two segments.

[Original report](gap-size.md) · [Plan 82860ced2](../../experiments/gap-size/plan.md)
· [Two checks 4797cfc09](../../experiments/gap-size/follow-up-plan.md)
· [Replay](../../experiments/gap-size/README.md) · [T02](../current/shared-rhythm.md)

## What is predictable at A's second click?

A coda is a series of clicks. Its opening gap is the interval between
clicks one and two. Let A be local label 2 and B label 1. Once A's second
click reaches the recorder, predict the absolute change in B's opening
gap between B's latest and next annotated starts. An increase and a
decrease of equal size count alike. This is conditional on observing
the next B start 0.1 to 10 seconds later in the same segment.

Require a B start immediately before A, two B starts and a previous A
within 30 seconds before A, with these three first gaps complete before
A starts. Exclude tied relevant starts, competing starts through the
decision and possible copies (B within one second and gaps within 2 ms).
Never skip an early B to find a better target. The outcomes are distinct
within each panel, although histories overlap.

* H predicts a change as large as B's last absolute change.
* F predicts 75% H plus 25% of the absolute difference between the
  opening gaps of current A and latest B. Larger mismatch predicts
  larger change.
* C uses the previous A instead, controlling for local style and averaging.
* R rotates current A gaps forward by one scored position within each
  segment, wrapping around. This timing diagnostic uses future information.

No fitting. Average absolute errors within dates then weight dates equally.
Require at least 30 cases on four dates and savings of at least 1 ms
against **each** of H and C. A candidate must also beat R and retain
positive gains against H and C on every single-date deletion. The two
additional checks were planned after the first result. No parameters changed.

## All three results

|Panel|Dates|REC with scores|Cases|H ms|F ms|C ms|R ms|F beats H|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Original S01|7|39|149|40.456|42.530|42.750|42.805|63|
|S01 with boundaries|7|44|203|39.798|41.641|41.780|42.031|89|
|Of these, recovered only|3|5|54|24.409|28.231|26.843|28.833|26|
|S19A sw103a|1|2|8|7.310|16.603|16.254|15.566|1|

The 203 include all 149 initial forecasts unchanged. The recovered subset
is a breakdown of the second row. Its date weights differ. The last row
is separate. No pooled estimate. F lost to H on six of seven dates in
both S01 analyses. Rotatable positions numbered 139, 193 and 8 in the
three tests. Shifting A made little difference to mean error in S01.

|Date and retained tag|Original n|Original H / F ms|Expanded n|Expanded H / F ms|
|---|---:|---:|---:|---:|
|2014-04-16 sw106a|9|5.01 / 22.88|9|5.01 / 22.88|
|2014-04-24 sw114b|9|5.31 / 10.45|9|5.31 / 10.45|
|2014-04-29 sw119a|4|174.15 / 151.19|4|174.15 / 151.19|
|2015-03-02 sw061b|64|48.40 / 52.21|111|40.65 / 42.53|
|2015-03-19 sw078a|14|25.13 / 26.40|14|25.13 / 26.40|
|2015-03-26 sw085a|29|12.67 / 21.70|34|16.64 / 25.80|
|2015-03-31 sw090a|20|12.53 / 12.88|22|11.70 / 12.24|

On deleting one date, H−F ranged from −6.246 to +0.559 ms originally
and −5.976 to +0.829 ms with boundaries. C−F ranged from −0.190 to
+0.537 and −0.284 to +0.443 ms respectively. These are sensitivity
ranges. Dropping March 2, the largest group, left H−F at −1.786 and
−1.837 ms. Only April 29 favored F over H. Its four cases have high
leverage. S01 lines 3417 → 3419 (A → B, header line 1) gave a change
of 354.33 ms against H 13.41 and F 80.26.

## Why the exclusions matter

S01 has 3,840 rows. We kept 2,491 across 103 segments on seven previously
studied dates, one tag per date. Other views and the six spent F04 dates
stay out. Of 1,033 role-2 candidates, the original screen removed 428
because five entire segments each contained a singleton (CSV lines
187, 866, 1667, 1908, 2114). That retrospective quality filter could
depend on later observations. It left 189 issued forecasts and 149
scores after 30 missing returns, nine early starts and one tie.

The sensitivity check treats those five times as hard boundaries.
No forecast, history, return or rotation crosses them. Two role-2
starts fell on boundaries. We excluded 118 overlapping starts, 510
wrong orders or absent recent B, 50 short histories, 89 unfinished
gaps, two ties and four possible copies. Of 258 issued, 39 had no
marked return in the window, 15 were too early and one was tied.
Of 54 recovered, 47 came from March 2, five from March 26 and two from
March 31. S01 lines 530 → 531 gave 5.38 ms against H 34.98 and F 47.19.

The separate encounter on 2016-04-12 comprises 134 rows in 14 segments.
Role 1 agreed with Focal across the table subset. We kept role 2 as A
and never pooled role 3 into it. Of 70 A starts, exclusions were 43 for
order, eight overlaps, five short histories and five unfinished gaps.
One of nine issued had no marked return. Lines 3136 → 3137 in S19A
gave 3.85 ms against H 3.58 and F 24.33. The descriptive margin was
missed. One date cannot support a replication claim or date deletion.

## Provenance and limits

[Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8),
[Project CETI S01](../../SOURCES.md#s01-dominica-dialogues), collected
and annotated by Shane Gero and the Dominica Sperm Whale Project,
curated by Sharma, Gero and colleagues. [Assayag, Gero, Paradise and
Diamant 2026](https://doi.org/10.1080/09524622.2026.2684665) retagged
DSWP data in [S19A](../../SOURCES.md#s19a-retagged-deployment).
Only sw103a is used there because other deployments can overlap S01.
See [#37](https://github.com/DenisSergeevitch/whales2human/pull/37)
and [#114](masked.md) for prior use. Separate CSV terms are unclear.
No source tables are bundled. Versions and digests are pinned in the replay.

The original study used retrospective acoustic assignments. Here only
recorder timestamps, local labels and first gaps are available for the
forecast. We cannot verify direct paths, echoes, hearing, travel time,
clock or filtering delays, movement or shared environmental influences.
The 100 ms guard does not prove causal order. Missing marks cannot prove
silence. Repeated whales and common annotation practices remain possible.
A second implementation using consecutive B starts checked every locator
and error against both CSVs. This checks arithmetic on the same records.

[#3](https://github.com/DenisSergeevitch/whales2human/pull/3) concerned
opening class, [#24](https://github.com/DenisSergeevitch/whales2human/pull/24)
a directional halfway adjustment, [#1161](https://github.com/DenisSergeevitch/whales2human/pull/1161)
the opening interval itself, and [#73](opening-instability.md) a binary
change. Here the target is unsigned change in ms at A's second click.
A screen of LOG.md and public titles and descriptions of 246 open PRs and
100 most recently updated closed PRs on 2026-12-22 found no exact match
for this rule and split. This screen cannot exclude unpublished work.

The next decisive test needs independent synchronized recordings with
two localized sources, continuous coverage and recipient motion before
sound arrival. The present result concerns anonymous timing only.
