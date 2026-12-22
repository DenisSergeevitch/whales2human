# Choices, written before any figure asked for was computed

Already looked at: column types, row counts per recording, checks of duration against gaps, and which calls two tags of one date share. No opportunity, lag or outcome was computed.

1. **Recording.** One value of `REC` (not a whole tag). The task defines roles within `REC`. Calls are never linked across two `REC` values. Rotations also slide within one `REC`.
2. **Adjacent starts.** Two consecutive calls in start order among all annotated calls in the recording, including one-click calls and any role. The earlier and later must differ in role. Pairs may share a call.
3. **1.5 s apart.** Lag <= 1.5 s, inclusive.
4. **Previous call of a role.** The last call of that role starting before its own new call, whatever its type. If that one does not qualify, the pair is dropped; no search further back.
5. **Finished before both starts.** `TsTo + Duration` of each previous call is earlier than the earlier new start (strict).
6. **Within 16 s.** New start minus the start of the same role's previous call <= 16 s.
7. **Regular opening.** At least five clicks; first four gaps sum to 360-600 ms inclusive; longest/shortest <= 1.5. Applied to previous calls only.
8. **At least two clicks.** `nClicks >= 2` in both new calls, applied after adjacency.
9. **Split five.** `nClicks == 5`; ICI1, ICI2 in 200-320 ms, ICI3, ICI4 in 100-200 ms, inclusive; (ICI1+ICI2)/(ICI3+ICI4) >= 1.4.
10. **Near and far.** Near: lag <= 250 ms. Far: all other opportunities, up to 1.5 s. The 300 ms version is the same with 300 ms.
11. **Rotation.** Lags fixed, outcomes slid cyclically in time order, every combination of slides equally likely. The mean is then exactly the sum over recordings of near_r * both_r / n_r, with the unshifted position included.
12. **Counted once.** Two opportunities from different tags of one date are the same if both calls have the same click counts, all gaps agree within 10 ms, and lags agree within 20 ms. The first in file order is kept, before counts and rotation. Clock offsets between tags are reported as a check. Only qualifying opportunities are compared.
13. **`recordings`.** Number of `REC` values with at least one opportunity after removing repeats.
14. **Bad gap.** File row 3514 has one gap that disagrees with its `Duration` by 6.95 s. `Duration` is used for the call's end. The gap is left as is.
15. **Tied starts.** Four calls share a start time with another call in their recording. File order decides which is earlier; the lag is 0.
