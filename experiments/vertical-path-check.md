# Post-score checks for T-640

All 27 first-click D values were positive. All 11 reverse failures
were on April 1. Check D across every click combination, count
uniformly positive switches with and without the primary timing
allowance, and reverse failures for every choice. Report how many
reverse failures require pressure (replace both gaps with zero).

Preserve repeated calls by flipping entire connected chains of
switches (share a link), whole REC pairs and whole dates. Enumerate
all binary flips and count those tying or beating the original
positive first-click count or matching its zero violations. These
are sensitivity counts conditional on the observed switches, not
independent trials or validated randomization probabilities. Repeat
after excluding any switch with another row starting in between on
either tag. No change to the original criterion.
