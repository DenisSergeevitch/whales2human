# Printed precision leaves all three failures intact

Of 1,365 otherwise eligible pairs, none lies exactly at 0.100 ms. Replacing the binary floating-point gap comparison by decimal subtraction reproduces the same 407 original and 365 fixed edges, including recomputation of disputed links. The largest fixed edge spans just 0.094 ms.

The [producer](../who/who.py#L48) prints three decimals in milliseconds. Giving each selected peak a closed ±0.0005 ms interval lets the component span change by at most 0.001 ms because both extremes can move. The three violating fixed components span 0.110–0.140 ms as printed. Even the smallest remains at least 0.109 ms. No other fixed component can reach 0.100 ms, and none of the 150 can reach 0.200 ms. The shortest paths joining a violating pair range from two to three edges. Shortest paths between the extreme peaks have the same range.

This [post hoc check](round-plan.md) holds peak selection and topology fixed under rounding. It does not bound measurement errors, prominence rounding or changes in which peak is selected. Run `python -IB experiments/id-ipispan/round.py` from the repository root with the [#3603 inputs and credits](../recheck-company-identity-conflicts/results.md) to reproduce [aggregate results](round.txt).
