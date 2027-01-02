# The lag veto rejected all targeted compulsory substitutes

The [independent chain intersection](check.py) agreed with #3651 on
every intact mandatory edge. The veto kept 76/76, 195/195 and 59/59
mandatory reference links in date order and issued no unlisted links.
That leaves 36 of the 366 ledger links outside the mandatory set.

After removing a partner alone, no rival was compulsory. In each
direction, removing the rival's owner as well forced three substitutes
in 24 targeted trials. All three failed the lag check. The first date
had no such trial. See [daily counts](check.txt) for both directions.
These targeted trials share recordings and cover only a subset of the
[planned](plan.md) second losses. They cannot establish robustness to
every deletion or validate the clock-derived ledger independently.

Run `python3 -IB experiments/id-linklag/check.py sperm-whale-dialogues.csv`
with the S01 table. The [four-mark code](../coda-sequence-links/four_marks.py)
supplies the checked roster and gates. At each edge the recount intersects
the mandatory sets of all longest predecessor chains, adds that edge,
then intersects over all longest endings.
