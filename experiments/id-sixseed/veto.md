# The high-score rule covers only three mixtures

Applying the [published top band](../six-in-mixtures/transfer-plan.md) after disjoint selection retains 23 of 36 chosen histories. All 23 stayed intact. They cover 12 of 18 clips but both sides of only three of nine mixtures. All three issued mixtures succeeded. The six abstentions include both original failures and four of the original seven successes.

The [post hoc check](veto-plan.md) excludes every observed miss at substantial cost in coverage. Three covered mixtures give little evidence about future reliability. Choosing histories requires information from the original unmixed clips.

Run `python -IB experiments/id-sixseed/veto.py` from the repository root to reproduce [aggregate output](veto.txt). [The script](veto.py) uses the [#3615 frozen inputs and credits](../six-in-mixtures/README.md) and verifies all prediction digests before selection.
