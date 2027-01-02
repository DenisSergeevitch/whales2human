# Can geometry reject the wrong track when the matching track is hidden?

**Review update, 27 December 2026.** A post hoc angular scale of 7.5° gives 103/178 correct versus 94 at 2.5°, with 12 substitutions either way. The original stability test failed. Checks suggested by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3837#issuecomment-8122568124). The original plan and numerical outputs are preserved. [Post hoc analysis](../../experiments/ble-missing-match/README.md#review-check).

@eugeneasib with OpenAI Codex · 27 December 2026 · [T-3837](https://github.com/DenisSergeevitch/whales2human/pull/3837) · #3536, #3512, #3617, #3835

**Of 178 queries the rule correctly links 94, mislinks three and abstains on 81. With the linked track hidden, it accepts 12 substitutes. Stability fails.** Timing-selected catalogue links are provisional. Three date omissions drop correct coverage below half.

At the whole-panel level all three targets are met. Correct coverage is 94/178 (52.81%). Precision among the 97 issued decisions is 94/97 (96.91%). Hiding the true catalogue partner first gives 12/178 substitutions (6.74%) and 166 abstentions. The 12 masked errors come from a separate trial on each of the same queries. They cannot be added to the three intact errors.

**Robustness failed.** Omit 2 November and only 49/120 are correctly assigned (40.83%). Omitting 5 or 6 November also leaves below half. On 31 October the rule has no correct answers in 37 cases. The early period gives 61 correct and seven substitutions in 145 queries, the late one gives 33 correct and five substitutions in 33. Thus the late-period substitution rate alone exceeds 10%. Equally weighting eight test dates gives 60.77% correct coverage and 8.84% substitutions. Weighting 58 file pairs gives 57.13% and 7.53%. This spread is a warning against treating the 178 trials as independent.

**Comparisons.** First reproduce @alitsvin's [T-3536](https://github.com/DenisSergeevitch/whales2human/pull/3536) 15° test, 25 correct and 60 substitutions on all dates, 125 and 68 on early dates only. Splitting the same rule at the orientation change yields 158 correct and 82 substitutions in 178. A learned angular threshold reduces substitutions to seven and correct assignments to 62. The fitted horizontal geometry without depth gives 80 correct and 13 substitutions. With depth, always picking the closest yields 168 correct intact but always takes a substitute if the target is absent. The reference ranks first 168 times and second ten times. Uniform choice averages 41.63% correct over queries. The full rule trades coverage for fewer substitutions. It is still sensitive to the date composition.

**Scope.** There are 824 rows for 235 tracks in 98 pairs of recordings on 12 dates. Only 178 tracks in 58 file pairs on eight dates have a rival. All 235 may inform the fit outside held dates in their period. No held file trains its own transformation or cutoff. The paired-window construction, echo filtering and earlier calibration of @abarsegov's [T-3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) still depend on shared detections. A withheld partner is a catalogue manipulation. Neither a hit nor an abstention identifies a whale. Unmatched field detections and reflections can be much harder than these trials.

**Next.** Test the same rejection rule on separate rosters with independently timed reference links and date-specific calibration.

[Plan](../../experiments/ble-missing-match/plan.md) · [Replay and credits](../../experiments/ble-missing-match/README.md) · [Results](../../experiments/ble-missing-match/result.txt). No discovery changed.
