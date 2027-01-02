# How much selection would the negative endpoint need?

2 January 2027 UTC · Exploratory extension after the [primary](plan.md) results.
Nearest raw differences were +.09377 and +.09864 on all 79 and 57 cases
with separate control dates. Both lower endpoints were negative. Those
endpoints select on outcomes. They say little about whether a small
number of substitutions would suffice.

Use the two primary date allocations only. Keep every case, ban all
its panel's case dates and never reuse a control date. Starting from
the printed nearest assignments, find the fewest calls that must change
their control file row for the **raw** mean to reach zero or less.
Use exact units of 0.00001 as printed, no correction. Count any changed
row once, even on the same date. Give a feasible list of edits and a
lower bound by relaxing date conflicts and adding up the largest gains,
at most one per call. Solve the binary assignment with this extra score
constraint. If the simple lower bound falls short, verify the smaller
budget by optimizing the greatest possible gain with that many changes.
Show how many dates of the cases have to change in the witness only.
Changing any one comparison is the specific rival. A single edit
sufficing on either panel would make that panel sensitive to one choice.
No added claim about behaviour or random error.

Run `python3 -I experiments/one-gulf-date/replace.py DATA` with the same inputs.
