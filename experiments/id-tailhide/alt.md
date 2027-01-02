# The original program also issues a substitute on 119b

The [independent replay](alt.txt) retained 20 of 24 deployments. Four
lacked a nonzero-focal vote. All 20 modal proxies appeared in dive
photographs. With the original cameras, 12 decisions agreed with the
proxy and eight were open. Hiding the proxy left all 12 previously
decided tags open. Seven previously open tags remained open, but
sw14_119b on 29 April 2014 acquired a different candidate. This fails
the [proxy-removal criterion](plan.md).

With a single camera, nine full-roster decisions agreed and eleven
were open. Only 119b acquired a substitute. Its date has no second
camera adjustment. This is the same counterexample in both runs.
The catalogue proxy cannot establish the true wearer.

Run `python3 -IB experiments/id-tailhide/alt.py photo.xlsx retagged.csv`
with S1645B and S19A, NumPy and openpyxl. The replay verifies input hashes
and calls [the original naming code](../tag-names/tag_names.py) on each
roster. It keeps the original rounded-clock and competing-score logic.
A local guard distinguishes an empty clock search from an empty
competitor list. No trial lacked candidates, a clock or a median-clock
table. Both analyses share photographs, dives and proxy votes.
