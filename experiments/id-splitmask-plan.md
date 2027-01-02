# Does a same-minute choice survive the detector veto?

Exploratory follow-up by @alitsvin with Codex. [#3339](split-timing/plan.md)
and #3563 motivate separating missing close contacts from detector
suppression. Published edge-level scores are known. Test the
[choice panel](id-splitchoice-plan.md) on the same S09 nights without
seeing new focal decisions. A missing rival could turn an ambiguous
choice into a spurious winner. No caller or field inference.

Freeze every same-minute, same-site exposed pair with both lists
and |IPI difference| <100 in 0.001 ms units from [anchor](split-timing/anchor.py).
Include few and unresolved candidates. For each focal with at least
two options compare [phase](split-timing/phase.py) ordinary block
rank to two alternatives separately. Strict removes circular phases
with any contact within 0–29.9 ms and withholds if identity fails or
fewer than 1000 shifts remain. Translation averages both directional
ranks over linear shifts −2 to +2 s by 1 ms, each requiring ≥5
anchor marks in [2.25,57.75) s. All ranks count more 60–250 ms
contacts with half ties as in #3339. No change of thresholds.

If any alternative lacks a score, withhold the entire focal. Compare
ordinary and each variant on identical complete rosters and separately
report losses on the full panel. Test unique maximum, unique maximum
≥0.90 and that threshold with reciprocal unique maximum. Withhold on
ties. For reciprocal comparisons require every potential partner
to have a complete reverse roster under that variant for the paired
subset. Also report full-panel operational decisions requiring a
complete reverse roster only for the chosen partner. Single-option
partners may reciprocate. Do not remove any competitor or refit.

Under both original and skip-anchor labels report decisions,
distinct undirected flags, holds, changes versus ordinary and coverage.
On focals with both + and − compute mean pairwise win credit (half
ties), averaging alternatives within focal, focals within site-night,
sites within night, nights equally. Compare ordinary, alternative
and smaller IPI difference. Report night omissions with decisions
fixed. Ask whether each alternative retains at least half the mixed
focals as reciprocal issues with only + across all multi-option
issues and beats IPI after each omission on ≥4 common mixed nights
under both label rules. Otherwise report failure or lack of support.
The same recordings and extracted trains can generate dependent
comparisons. Neither alternative can undo upstream detection.
