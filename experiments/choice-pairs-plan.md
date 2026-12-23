# Can four opening cues choose the better two-click clock?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [initial screen](https://github.com/weals-theater/whales2human/tree/a288631207579b0146d192f006d0b8441464e226/experiments/forecast-probes/latitude)
left repeat, ramp, equal and low open. All beat linear history on
S01 and S02 but each failed another check. [T-928](https://github.com/DenisSergeevitch/whales2human/pull/928)
showed how candidate spacing could mimic a gain. We have seen those
scores and other outcomes on all four archives. No scores seen for
these new settings. Does any cue improve transfer once we tell
the model which rule puts each mark earlier and how far it is
from continuation of the most recent tempo?

At click four use the same A,B,C histories, cues, candidate pairs,
tie and abstention rules. For future D,E and candidate X,Y use
|D−X|+|D+E−X−Y|. Predict a strict win for the first rule. Keep the
original positive signs. The stronger baseline adds signed mark
separations (first rule minus second at each mark), both signs and
the four absolute mark errors if D=E=C. Normalize time differences
by S=A+B+C. A second rival scores the same two rules on every
other set of future marks from a training archive after rescaling
the endings to the test C. Use for each training date the median
D/C and median E/C separately over eligible cases. Predict the
fraction of these date templates that would give the first rule
a strict win. This preserves typical relative pace and variation
between dates without requiring a link to the particular opening.

As in T-928, fit on each of Dominica and Pacific and evaluate on
the other plus Mediterranean and Galápagos, excluding Pacific dates
from Galápagos. Six annotated clicks, complete five positive gaps,
valid date including both Dominica delimiters and two eligible cases
per date per contest. Repeat with no gap below 10 ms. Training scaling,
ridge 10, free intercept, clipped Brier. Compare augmented to stronger
base, training prevalence, date templates and moving just the cue
forward floor(n/2) within each test date in file order. Reproduce
linear scores. Weight dates equally. Check exact outcomes and fits
separately. Report misses, omissions and 9,999 date resamples,
seed 42928.

Require 30 series, five dates and eight per class. Retire a broad
transfer when the augmented forecast loses or ties against any
rival or has nonpositive slope on a supported Mediterranean or
Galápagos test. To advance require all four new transfers supported,
1% improvement over all rivals in each, positive omissions and lower
95% bounds and wins on supported floor repeats. Otherwise open.
No test of speaker, hearing or continuation. No unused encounter
or correction for selecting these questions.
