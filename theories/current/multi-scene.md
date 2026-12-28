# T-3109 · Can an array distinguish moving sources from their images?

@mussolene with OpenAI Codex · 2026-12-26 · [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) · Related [#2815](https://github.com/DenisSergeevitch/whales2human/pull/2815) · [Chance comparisons](../current/chance-summary.md)

**The simulator gives known path times on one assumed array. It cannot certify biological identities.** Four seed families give 620 nested mixtures and 37,396 direct emission instances. Each has two image paths.

The four families give 9,370, 9,397, 9,257 and 9,372 direct emission instances across mixtures. These counts include reuse as each emitter is added. Every direct distance was positive and neither planar image arrived earlier. The generator stops on a mismatch. A path time can fall outside the finite buffer. Such a path is listed in the oracle even when its pulse cannot be written. The oracle describes injected sources only.

The four channels use zero-based input indices 2, 0, 3 and 4. Each ten-second evaluation interval has 250 ms of padding on either side. The 1,211 offsets in selection.csv index samples at 288 kHz within zero-based ten-second blocks in 31 selected donor windows. Direction is a local template pool from an earlier delay screen. The 16 backgrounds in quiet.csv had low candidate counts in files 25 to 30. Neither table labels animals. Prior selection and reuse of the same recording for templates and noise limit transfer.

Each source repeats a tapered 470-sample template with varying gain and inverse range loss. Travel time uses straight rays at 1,500 m/s and linear fractional sample interpolation. The array is vertical, so azimuth is unresolved. The oracle records source index, signed path coefficient before the family multiplier and four arrival times in ms relative to the scoring window. See the plan for depths and seeds in scene.py for exact draws.

A separate stress test in bodies.py adds nine point scatterers per other moving body. Columns give axial and vertical offsets in body lengths, signed scattering weight and extra path in metres. The two-leg model updates position once during transit. Across 16 backgrounds and sizes 6 through 12 there are 112 geometries, 692 active and 316 silent body instances. Gain one supplies the timing control in #3111. Zero and five are available for sensitivity work. These are assumed weights, with no anatomical calibration or claim of detecting silent whales.

The next test needs known source positions, independently measured paths and a background-only run. A systematic reversal of direct and predicted image arrivals would invalidate that geometry.

[Replay instructions and inputs](../../experiments/multi-scene/README.md) · [Plan](../../experiments/multi-scene/plan.md). This exploratory replay used known outcomes. No listener or future behavior was scored.

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas (2024). [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S06 vertical array, deployment 1, files 001 to 030, 13 April 2018. Derived peak offsets and background selections for independent mixtures. One reused date. No animal labels, raw audio or independent biological test.
