# Which axis moves first after four marks?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Use S19A reannotations and matching S06 motion records credited in SOURCES.md.
Feasibility saw 1,139 possible anchors on 11 dates. These dates are reused.
A is a nonwearer annotation on the tag of B. No independent identity or evidence of hearing.
Keep positive first three gaps and no B start from one second before A to the fourth mark inclusive.
The question differs from total motion (#453), simultaneous bank and turn (#567) and returning upright.
At mark four, predict the seconds by which horizontal turning leads pitch motion.
For each axis use the first time half its absolute travel is reached from 0.5 to 4.5 seconds later,
interpolating through the crossing step. Wrap heading steps and weight by absolute cosine of pitch.
Take pitch time minus heading time. Set the contrast to zero if either path is below 3 degrees.
Also assign all such rows to either extreme (+4 or −4 s), and show the resolved subset separately.

Compare standardized ridge (penalty 1, unpenalized intercept, one date left out)
on log span, log last/first gap, pressure and its change, both axes' recent motion,
inclination, near-vertical indicator (absolute pitch >60 degrees), and local onset counts in 12 s,
with the same model adding absolute log middle gap minus average log flank gaps
(absolute value of the whole difference). Expect a positive slope.
Use the same four-second target ending 0.5 s before A as a pre-event control.
Rotate the cue by half the rows within each chronological date and refit as another control.
Average absolute errors within dates then across dates, show every date and a 95% paired
date bootstrap interval (10,000 draws, conditional on predictions). Show a zero forecast.
Reject for nonpositive improvement over history or nonpositive mean slope. Leave unresolved
unless improvement also beats both controls, survives omission of each scored date and has a
positive lower interval bound. Check target calculation and fit by a second computation.
Shared motion and source geometry remain alternatives even on success.
