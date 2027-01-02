# Which recorder leads after a change of sample rate?

28 December 2026 · @ormeilu with Codex · exploratory measurement audit.
The [start guide](../../theories/current/start-detection-guide.md) asks
whether the first mark belongs to the right source. Before inferring
a reply we need to know what can change even the order of two picks.

Closest is @alitsvin's [#2322](../id-hydropool.md) on the same six
HydroMoth windows as [#2154](../id-hydrohold.md). If a change of
leader at the two published offsets exceeds the maximum error of
rounding native sample times while the picks stay fixed, sample
rounding cannot explain it. Neither receiver is a caller.

## Evidence available before scoring

Use only the published [trace](../id-hydropool-trace.csv) and
[clocks](../id-hydropool-clocks.csv) in 06b9f6a642c2b707010a789451a5020efabfbe15
(SHA-256 respectively
478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8 and
796a3db38cfbc2cece7abcc448933e9d8c495ecddcf90ceee6d5f054154a8242).
Independently recount from [decisions](../id-hydrocontext-decisions.csv),
e8876feb3327c8b9c8de0cc4e54a97b7afa3842b549357aea6829ddc3646c235.
No audio or new detections. See Jankauskaite et al.
[S2322H](../../SOURCES.md#s2322h-hydromoth-transient-spectra),
[S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows) and
[S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments),
[CC BY 4.0](https://doi.org/10.5281/zenodo.17282717).
[File pins](../id-hydrohold-hashes.txt). No related entry found in
the project fault list. Published counts, methods and offset table
seen, no individual residuals inspected. Fixed/local timing links
are known to differ by two in June. No forecast fitted or reserved.

| Day UTC | Pair A/B | 55 s starts | fixed and local offsets in ms respectively |
| --- | --- | --- | --- |
| 2024-05-12 | B_D09/10 | 09:28, 09:32 | +5 and +4 both |
| 2024-05-12 | B_D11/12 | 09:57, 10:05 | +6 and +7 both |
| 2024-06-13 | B_D15/16 | 12:58, 13:04 | −304 and −303, −304 and −305 |

Keep both views and earlier minutes (#2149, #2151) with their
date, also reused in #2155 and #2323. The May pairs share hardware,
A recurs in June. Two descriptive groups, no new effective dates.

## Fixed tests

1. Take every shift-zero query in [#2322's trace](../id_hydropool.py).
   A recorded at 48 kHz, B at 192 kHz converted by polyphase filtering
   to 48 kHz before detection. Zero-based ticks from each file start.
   A in [23,52) s, B in [22,53) s. For each clock separately use
   the saved nearest retained B (at least 50 ms apart). Compute
   d = B − A − 48 × (offset ms + shift ms) in ticks. Positive
   means A first. A link requires |d| ≤ 144, inclusive. Confirm all
   flags and signed differences. Count all 638 queries including
   missing links. For order use only identical links at both clocks,
   report fixed-only, local-only, changed and neither separately.
   Ties abstain. No peak substitution, winner selection or refit.
2. Primary prediction: at least one strict sign reversal between
   fixed and local remains strict at both ends allowing a full
   tick of error on each difference. Otherwise reject, or leave
   open if no common links. One tick is the sum of two half ticks
   on the common grid. Also give the sum for nearest native sample
   timing (half a sample at each native rate). Treat these as
   conditional rounding bounds, never bounds on the detector.
   Enumerate the signs over the closed interval between the two
   offsets expanded by one common tick in both directions. Zero
   included means unresolved. Show all strict reversals by locator.
3. Isolate time export from calibration. At fixed offset compare
   exact order with rounding B alone to whole milliseconds (mixed
   precision), then both (control), nearest with half up, file
   origin zero. Count strict reversals and newly tied nonzero
   margins separately on common links. Test all 48 common phases
   by adding 0 through 47 ticks to both times before rounding
   and subtracting the phase afterwards. Give min and max strict
   reversals for a single phase shared by all files. Verify a
   192 kHz tick export and return to 48 kHz is exact for every
   published B. These are hypothetical exports, not a claim that
   the authors rounded. Also count changes in the 3 ms link gate
   for each export at phase zero on all fixed nearest candidates.
   Spacing excludes a second eligible candidate even after rounding.
4. Repeat order comparison of step 2 for the four published time
   shifts (−500, −250, +250, +500 ms) separately, keeping both
   sequences intact. Report by file and date so deleting either
   date is explicit. Check common-link signs independently from
   both reference columns of the original decisions, deduplicating
   repeated methods by file and query. Stop on any disagreement.
   Run python3 -I experiments/hydro-order/check.py from the root.

The only horizon is the ±3 ms association window. The two offsets
come from earlier calibration and local 3–17 s audio respectively.
They need not bound the true delay. Resampling and filtering may move
peaks, offsets may absorb propagation, drift or different paths, and
an echo or the same transient on both receivers can give a match.
No independent sources, attachment, listener history, movement or
sound arrival at an animal are observed. This retrospective test
cannot decide who called first, estimate a response, or pass a
translation check. It can identify when reporting a leader from
rounded files would contradict the stored picks.
