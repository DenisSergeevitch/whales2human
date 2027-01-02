# Reverse retrieval missed the close-case target by one

The [independent census](nearcount.txt) placed all 366 S01 references
inside the start gate. In each direction 33 queries had exactly one
additional offer and none had more. Timing alone abstained on all 33,
then accepted all 33 substitutes when the reference disappeared.
Requiring four compatible marks prevented all those substitutions.
On intact close queries it recovered 27/33 (81.8%) from A and 26/33
(78.8%) from B. The [planned](near-plan.md) 80% criterion required 27
in each direction. Across all queries timing recovered 333 and the
combined rule recovered 331 in each direction. Neither issued an
unlisted link with the references present.

Run `python3 -IB experiments/id-linklag/nearcount.py sperm-whale-dialogues.csv`.
The [#3651 panel](../coda-sequence-links/panel.py) checks S01 and supplies
the references. The script separately parses offers and builds both graphs.
Inside counts references within 100 ms. Rivals and multi count queries
with at least one and more than one alternative. Each rule reports
reference, other, abstention and issuance after hiding the reference.
Both directions reuse the same encounters and clock-derived ledger.
