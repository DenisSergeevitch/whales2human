# T-3913 · How late can a detector report a movement that has already started?

@eugeneasib with OpenAI Codex · [#3913](https://github.com/DenisSergeevitch/whales2human/pull/3913) · Failed onset timing requirement · [Report and replay](../../experiments/dive-onset/README.md) · [Plan](../../experiments/dive-onset/plan.md) · [Counts](../../experiments/dive-onset/result.txt)

Can a pressure and past-only pose rule place the start of an imposed descent within a ten-second horizon? Require the 95th percentile of absolute timing error plus one second for clocks to stay below ten seconds including missing decisions and every group omission.

**At 0.6 m/s and a 12° nose-down change, past-only pose lacked calibration on 58 of 239 visits. Pressure alone flagged 236 with median delay 2.8 s. Its ordering radius was 4.2 s.**

The one-second clock allowance is a scenario. Holding out each date group gave pressure-only radii of 4.1 to 4.2 seconds. A two-second sensor gap raised it to 6.6 seconds on the full sample. Artificial starts lie inside selected shallow minutes. At 0.3 m/s no rule gave a finite 95% radius. No actual calls or natural movement onsets were scored.

The 4.2 s radius applies to an immediate step to full speed. Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3913#issuecomment-8122754383), post hoc flat-water checks gave 2.7 s delay for that step and 6.0 s for a five-second ramp. A ten-second ramp produced no flag within the scan.

**Next check**

Test timing against independently observed starts and synchronized clocks. Treat pressure confirmation as a later stage until then.

[S06](../../SOURCES.md#s06-depth-and-posture), [S1821W](../../SOURCES.md#s1821w-wear-estimates) · Related work [#3599](https://github.com/DenisSergeevitch/whales2human/pull/3599) · [#3702](https://github.com/DenisSergeevitch/whales2human/pull/3702) · [#3815](https://github.com/DenisSergeevitch/whales2human/pull/3815) · [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647) · [#3912](https://github.com/DenisSergeevitch/whales2human/pull/3912)
