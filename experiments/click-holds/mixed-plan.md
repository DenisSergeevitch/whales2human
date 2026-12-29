# How many forced inactivities can unmarked wearer clicks replace?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory extension of [the timing check](plan.md) for
[#4478](https://github.com/DenisSergeevitch/whales2human/pull/4478).
Local commitment after computing the original aggregate costs
and the secondary sample size. Both original predictions have
failed in the preliminary run. On the primary roster at D = 100 ms
and r = 100 ms, using one correction per train, 26 inactivities
are required under accumulation, with a lower bound of 25 gaps
needing a hidden click if every marked arrival is active. I know
that the accumulation and last-arrival costs differ on very few
trains across the full r range. I have not tried to recover a
schedule containing hidden clicks or checked mixed costs.

Keep D = 100 ms, the primary roster, all four correction allowances
and both the full r range and the fixed r = 100 ms. Allow H hidden C
marks in the scored intervals, keeping all recorded marks, at least
15 ms between successive C marks and no change to X. Reset the
same accumulation rule at each inserted click. The roster remains
frozen. A hidden mark does not enter the nomination or quality
checks. Count activity from the new immediately preceding C mark.
Ask for the minimum number of inactive X marks at each budget H
from zero through a feasible all-active solution.

For a necessary lower bound, a single hidden click can remove the
requirements in at most one original gap. Give each chosen gap a
free pass, optimizing corrections and the common r. Attempt to attain
this relaxation with explicit ordered marks, times and schedules.
Verify each upper bound by forward simulation and check spacing and
corrections. Allow equality and report any reliance of a construction
on simultaneous arrivals and C marks. Retain any gap between bounds.

As an identifiability diagnostic, report how often the two main
costs differ as functions of r at D = 100, 50 and 15 ms. The r
range is unchanged. This check is descriptive and cannot establish
a preferred latency. No new biological claim or appeal to an
independent sample.
