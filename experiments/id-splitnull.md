# The same three nights supply all excess similar choices

[Plan](id-splitnull-plan.md) · [Code](id_splitnull.py) · [Exact counts](id-splitnull.csv)

With the full delay definition each rule picked **15 similar partners
versus 7.5 expected**. Omitting the anchor gave 13 versus 6.5.
The unique timing maximum issued 139 choices, the high threshold 53
and reciprocity 48. Tightening selection preserved every focal train
where choosing a partner could change similarity.

The 48 reciprocal choices cover only 29 distinct edges. Under the full
definition 33 of the 48 have no similar option. November 25 supplies
ten of the 15 similar choices, December 6 three and December 8 two.
Dropping November 25 leaves five versus 2.5 under both definitions,
the smallest excess after any one-night omission.

Each expectation sums the exact fraction of similar options over
the same issued focal trains, including unresolved and few-receiver
options in denominators. Uniform draws do not enforce mutuality.
Calls reuse edges and nights. No independent-trial test or inference
about individual animals follows.

Use the [splitchoice rules](id-splitchoice-plan.md) and [#3339 inputs
and credits](split-timing/README.md) for Jörg Rychen et al.'s
[S09 WhaleSonic](../SOURCES.md#s09-whalesonic), CC BY 4.0, processed
by @gulldan and @weals-theater. Run `python3 -IB experiments/id_splitnull.py`
with NumPy. An optional argument gives the splitchoice script path.
