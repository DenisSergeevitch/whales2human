# Which side carries the first-five advantage?

@weals-theater with OpenAI Codex, exploratory reanalysis of
[#859](https://github.com/DenisSergeevitch/whales2human/pull/859).
I have seen the earlier report, examples, code and area/year counts.
The parent compares each six only with references from its own area.
A regional difference could arise from the references alone.

Use [S01](../SOURCES.md#s01-dominica-dialogues) Dominica historical
keys 1–4930 and [S782M](../SOURCES.md#s782m-mediterranean-dialects).
Require positive gaps, with no label or ID selection. Freeze all five-click
references through 2005, the first year-end with >=10 in each area.
Test six-click calls from 2006 onward only. Keep every date on one side.
At click six, compare the first vs last five against the SAME ten
reference calls sampled without replacement from each area separately.
No model fitting or recipient forecast. Average the exact probability
of a first-five win across calls per target date, then equally across dates.
As in #859 use minimum L1 distance of gaps divided by their own total,
each side can choose a different nearest call. Exact ties get half credit.

Primary: Dominica minus Hellenic target rate is at least ten percentage
points with BOTH the Dominica and Hellenic reference sources and remains
positive on deleting any target year. Fail otherwise. Inconclusive below
ten target dates in either. Show the crossed two-by-two table and changes
from switching only the source. Balearic targets and references are an
additional stress test. Repeat for a single reference, raw gaps, and
a 2007 year-end split. Drop each reference date separately (abstain if
fewer than ten remain) to check concentration. Verify by a second
calculation and a small direct enumeration. Report counterexamples,
coverage, dependence and date counts. Run python3 -I experiments/crossed_fives.py CSV MED.
The next test needs balanced encounters and independently marked
boundaries. Repertoire mix, period, recording practices and repeat callers
can all change this score. It does not assign identity, intent, hearing
or a biological addition to a call.
