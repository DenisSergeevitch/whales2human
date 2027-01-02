# The independent recount agrees on all 47 summaries

[Plan](id-echocheck-plan.md) · [Integer check](id_echocheck.py)

Using the original derived tables and a separate checksum index gives
the same [eligible totals](id-echofresh-audit.csv). Pacific eligibility
leaves 121 files, 1,334 calls and 79 UTC dates. In the Gulf, all 4,202
call signatures already occur in the prior tables, including multiplicity.

The independent microsecond implementation reproduces all 47
[summary rows](id-echofresh-summary.csv), including paired deployment-day
averages and omissions. Three of eleven near pairs pass the prefix and
all three continue. They are confined to PHR A 04 on 18 June and
6 July 2011. Removing that deployment leaves no passing near prefix.
No prefix passes among 136 controls. Agreement on arithmetic cannot
resolve this missing comparison or verify an acoustic source.

Run `python3 -IB experiments/id_echocheck.py` with the [primary
tables](id-echofresh-plan.md) alongside the script. It reads no audio,
imports no parent scorer and writes no individual decisions.
