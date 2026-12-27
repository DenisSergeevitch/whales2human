# Which way is up at BLE2019-705?

[Plan](id-rayframe-plan.md) · [Code](id_rayframe.py) · [Daily counts](id-rayframe.csv)

Use **V = (−0.01701585856, 0.02430116449, 0.99955986012)** and elevation in degrees given by arcsin of the clipped dot product of V with the unit direction. The third coordinate is along the mast. [The recorder row][meta] gives lean 1.7° toward 125° and [the changes table][moved] has no override for this deployment. The [producer][axes] computes V from (sin lean cos toward, sin lean sin toward, cos lean). Use these angles at full precision. A compass rotation is unnecessary.

[The click writer][writer] projects delays onto three local arms, stores those components to three decimal places and separately computes [height][height] from the normalized unrounded vector to 0.1°. [#3139][early] renormalizes the rounded components and uses a normalized componentwise median of directions in a cap. These axes give the B alternatives in [#3536][fork]. All 145 saved axes matched the reconstruction within 1e-10 per component.

Across 24,635 early filtered B detections in 71 selected windows, mean absolute disagreement with released height was **0.027702°** (maximum 0.085500°), versus **1.057724°** (maximum 1.772641°) using only the mast. This checks the coordinate convention. Released height cannot establish absolute accuracy because it uses the same calibration.

## Echo dependence

[Arm lengths][arms] were estimated from loud clicks ([1,290 recordings][armfit]). [The tilt fit][lean] iterates between finding echoes and estimating the vertical from their planes. It uses [8,932 minutes in 703 recordings][leanfit]. [A separate height fit][heightfit] differs by 0.7°. The precise contributions of these 71 windows to the calibration are unknown. No sample exclusion for these queries is established.

[The producer][all] passes the full detection array to the click writer. Although [track extraction][flags] removes inferred echoes, the click table retains them. The flag uses whole-recording [direction and delay tracks][tracks] and defaults to false outside the 60–40,000 detection screen. The early grouping uses loudness, similarity, frequency, vector norm and timing without reading height, echo or track membership. An explicit echo flag therefore cannot directly select these alternatives. Shared calibration and detections make the flags unsuitable as independent validation.

Among 5,574 thinned early marks of 145 B alternatives, **1,672** carried echo flags. At least one was flagged in **66** alternatives, a strict majority in **53**, and every mark in **3**. No conflicting flags occurred at the matched rounded microseconds. These counts describe the retained timing series, which can differ from the cap members used to estimate the axis. No alternatives were dropped. Independent attitude measurements and labeled arrivals would be needed for a physical check.

## Replay

Follow [#3536 roster instructions][replay] with the four [#3139 inputs and credits](id-bandnull-approach.md#reproduction) from [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Put the resulting local fork.json in that input directory. Run `python3 -B experiments/id_rayframe.py "$INPUTS"` with Python 3.11, NumPy 2.3.5 and DuckDB 1.2.2. The script checks the four files and roster against their pins.

[meta]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/recorders.csv#L8
[moved]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/moved.csv
[axes]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/listen.py#L43-L76
[writer]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/tables.py#L136-L158
[height]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/adeon/lander.py#L254-L258
[early]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/id_bandnull_approach.py#L49-L86
[arms]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/place.py#L168-L180
[armfit]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/arms.txt#L7
[lean]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/place.py#L125-L165
[leanfit]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/lean.txt#L10
[heightfit]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/heights.txt#L6
[all]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/tables.py#L99-L133
[flags]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/whale-minutes/listen.py#L134-L152
[tracks]: https://github.com/DenisSergeevitch/whales2human/blob/0a86b2938c1c5ffa927c21507b96661538009405/experiments/adeon/lander.py#L479-L588
[fork]: https://github.com/alitsvin/whales2human/blob/abaf0519ed30f53521e770f6b42581c596fae5b7/experiments/id_landfork.py
[replay]: https://github.com/alitsvin/whales2human/blob/abaf0519ed30f53521e770f6b42581c596fae5b7/experiments/id-landfork.md#replay
