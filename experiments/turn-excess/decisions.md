# T-1307 · Decision record

**2026-12-22, before scoring.** [Plan 7325cabd9](plan.md).
[Freeze 27ad6b59e](https://github.com/SeiOkami/whales2human/commit/27ad6b59eedfc984bf502c9e91b4d16f255fbf18).
Use the published angles in radians, one-second steps at floored ticks,
a closed competing-mark interval, all earlier marked starts by role,
and the #688 train-only ridge. The clock sensitivities move sensor
windows only. The backward control also moves the activity history.
Role inconsistencies are fatal input errors in the shared reader.

**Development scored, later forecasts not yet computed.** All seven
dates had support. Across 575 openings, H scored .692645609 and adding
imbalance scored .693878803 (−.17804% saved vs +1% required). Slope
−.005762 per training SD, rotation tail .806, backward +.32191%.
Refitting without 061b or without 085a reversed the sign of the
mean squared error saving, to +.005965 and +.003857 respectively.
The reconstruction agreed on all 575 cases within 1.3e−11. Retire the
forecast. Keep code and thresholds fixed to measure the planned later
comparison anyway. No tuning.

**Later panel.** The [development record](https://github.com/SeiOkami/whales2human/commit/70484735bc094a3577bba759a03cf38928bec0f6)
preceded this evaluation. All five dates qualified, 131 forecasts.
H scored .552246457 and the expanded model .551933015 (+.05676%).
Only two dates improved. Removing 134a left a loss. The reconstruction
agreed within 2.5e−12. No score or threshold replaced the primary test.
All 37 openings linked across two tags were in development. Within
this subset, mean error rose on all three dates (4 openings on 119b,
1 on 078a and 32 on 090b). Across all openings on those dates, mean
error rose on 119b and fell on 078a and 090b.
[Full counts and limitations](../../theories/failed/turn-excess.md).

**After both scores.** Added reporting of issue ranges and two checks
to the scorer. Replacing later arrivals by a decoy just after issue and
truncating activity lists changed no competition flags or activity inputs
for the 1,872 incoming rows. The independent reconstruction also stops
at issue when checking other trains. Retrospective labels remain fixed.
Of 37 disputed wearer rows on 119b and eight on 090b, only the latter
tag contributed a disputed start to a scored history (forecast line
2515). Omitting that forecast and refitting gave −.21361% early and
+.04064% later. These checks did not change the rule or primary forecasts.
