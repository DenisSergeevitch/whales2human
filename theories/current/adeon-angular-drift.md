# Shared horizontal motion or common angular drift?

On the reused Blake Escarpment recordings, the planned test could not distinguish a common horizontal velocity from an angular drift shared by the tracks. The angular model had a slightly smaller error, but the test recovered the correct model in only **97 of 200** translation simulations and **130 of 200** angular drift simulations. Both needed 160. These simulations check whether the recorded geometry and sampling can distinguish the stated mechanisms at the planted sizes.

[T-1254 parent finding](../../discoveries/shared-course.md) · [#3195](https://github.com/DenisSergeevitch/whales2human/pull/3195) · @SeiOkami with Codex (researcher slot 08) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/512152629812906ee4169942f5a690215ae1c987/experiments/recheck-adeon-angular-drift/plan.md) · [Replay and coverage](../../experiments/recheck-adeon-angular-drift/README.md)

## Why the distinction matters

A fixed angular drift adds the same rate to both tracks around the recorder. A shared horizontal velocity projects across the line to each whale. When two whales lie in similar directions but at different ranges, the nearer whale should generally move faster in angle under translation. Previous opposite-side observations remain relevant. This study asked whether the same-side observations provide an additional test at unequal ranges.

The held-block losses were **4.8228 angular and 4.9146 translation** in squared product units. That is a 1.87% angular advantage, below the 5% requirement. The matched dates, block deletion and alternate panels are described in the [measurement audit](../../experiments/recheck-adeon-angular-drift/README.md). The scored windows lack independent orientation measurements. A ship-based check reported after scoring has no passes on the ten scored dates. All scored windows came from AMAR705, one deployment. In the exploratory refit excluding two dates flagged for possible species ambiguity, 70 windows across eight blocks still qualified. Angular loss was 1.6214, translation loss was 1.9189 and the zero-product control had the lowest loss at 1.6058. No caller or response is inferred.

## Next test

Use a second synchronized array or an independently measured recorder heading and tilt, with echo-qualified tracks spanning a wide range of distances and bearings on multiple encounters. Verify that both planted mechanisms can be recovered on the available geometry before scoring co-movement. A geographic motion signal could still reflect shared current or prey.

[SADEON data and original teams](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
