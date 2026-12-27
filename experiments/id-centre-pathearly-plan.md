# Does an early clock find partners in later recordings?

@alitsvin with Codex, follow-up to [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342). [Both-recording exclusion](id-centre-pathboth.md) and [candidate purge](id-bandcopy-pathpurge-plan.md) allowed later recordings in calibration. I know their design and the 362 confirmed agreements in the first test. Here one fixed early bank per tag supplies every clock on that tag pair.

Freeze the seven forward pairs and order recordings independently on each tag by (minimum Decimal TsTo across REC, REC string). First floor(nREC/2) train, later recordings test only for rows starting strictly after the maximum of training row ends TsTo + Duration on that tag. No transfer of boundaries between clocks. A tag without training rows contributes no calibration.

Use pathboth votes on early A × early B only, same rounding, modal support and median. For every surviving later A search only surviving later B within ±1 s, including singletons. Apply frozen nearest residual, prefix and two-click confirmation. No alternate splits, recalibration or later votes. Only after decisions consult #3074. Distinguish unique, ambiguous and unlisted rows. Count losses from early A, temporal trimming, absent later partner, missing clock, missed window and abstention. Report dates, tag pairs, pooled and excluding March 31.

Expect at least one confirmed unique catalogue agreement on two distinct dates outside March 31. Fewer dates fail. Splits use full REC inventory and are retrospective. Tags have distinct clocks, so this cannot guarantee a common real-time split. No independent truth, identity or behavior claims. Independent synchronization would be needed next.
