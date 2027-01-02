# The constant offset lost recoveries on 31 March

Replacing the printed line with the printed constant offset lost 397
correct matches and gained none in each direction across 1,830 deletion
trials. Every change occurred on sw090. There the opening recovery
count fell from 170 to 86 of 216 and the number correct at all positions
fell from 155 to 79. No candidate set changed on either other date.

Across all dates the respective totals fell from 296 to 212 of 366 for
opening loss and from 273 to 197 for all-position survival. Neither clock
issued a substitute with the reference present or hidden. These repeated
trials share calls and calibration data. The result shows sensitivity to
the chosen offset model on one date under the fixed 100 ms gate.

Run `python3 -IB experiments/id-linklag/dropclock.py sperm-whale-dialogues.csv`.
The [output](dropclock.txt) compares [matched-mark retrieval](drop.py)
with [both printed clocks](nearshift.py). Gains and losses refer to
switching from line to constant. Hidden counts unique offers issued after
reference removal. Rows marked `every` require all five positions correct.
