# Prescore implementation notes

Recorded 2026-12-26 under [#3228](https://github.com/DenisSergeevitch/whales2human/pull/3228) before reading any new endpoint. The frozen plan remains unchanged.

- Require finite projected coordinates. The at-most-660 s age screens include equality. Preserve the true receiver and sender track indices for both arms. The virtual control search excludes receiver prefixes whose last index is the focal prefix's index, which cannot meet the three-period separation anyway.
- The retrospective later-cue screen uses marks emitted strictly after decision and before that arm's 120 s window end and projected to arrive in that arm's window. For primary day links use the nominal window end. Retain the original #3028 group map for its replay, including the original code's symmetric-panel and later-window day links.
- For removal of the largest group retain the original fold assignment of every other group. Only the fitting and score inputs change. Confidence intervals use group means from the surviving paired rows.
- In the short-window arrival sensitivity, place the equal before/after spans at each tested lag rather than comparing unequal spans. Report both endpoint checks alongside the nominal decision. For the secondary endpoint, report the early-mark count benchmark and the binary incidence separately.
- The published fallback flags are zero only for available values. A previous sender position from any earlier listed mark can supply separation and age in the #3028 panel, with change in separation and prior gap unavailable if there is no penultimate sender mark.
