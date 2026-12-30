# Follow-up after the corrected radius results

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Post hoc.** In [the corrected results](run.txt), 33/47 fit
under the 1 km cap with or without the reply condition. Fourteen
fail even without a reply. All 47 fit within 5 km. Six require
over 1 m extra path length for a reply. All 47 allow 10 ms,
45 allow 20 ms, five allow 40 ms without a cap.

Can we get sharp minimum radii for **any** specified delay
without solving a general LP? The candidate method arose after
those scores. It has not yet been implemented. Keep the primary
results, including the failed prediction, unchanged.

Use distance units. Let P be the largest lower mark for the first
pulse. For a radius m shift the first emission to u = P − m,
without loss if possible. Write t for the difference between
emission times. Connect the sources by an edge t − R. A shorter
alternative path is acceptable. On the receivers form an auxiliary
metric by adding this edge length to every cross-row distance.
Take the largest compatible distance to each source by the envelope
of the upper marks minus the emission times, capped at m, using
that auxiliary metric. The resulting distances should be m minus
a constant for the first row and m minus the maximum of three
lines with slopes −1, 0, 1 for the second. The constraints on
sums then make twice the needed radius the minimum of a maximum
of five lines in t. Derive and check the formula, including lower
bounds on t. Give enclosing rational intervals by monotone outward
rounding rather than assuming rounded distances form a metric.

Check all 47 primary range intervals with and without the reply
condition against the earlier full LP certificates. Also report
how many of the 47 fit within a kilometre and within 5 km at each
of the six planned response times, including cases with no finite
solution. Test at least 100 artificial problems with varied receiver
counts, dimensions, response times and supplied intervals against
a full LP, and verify constructive examples by shortest paths.
An inconsistency stops the new formula claim.
