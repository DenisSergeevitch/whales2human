# Do simultaneous alternatives share marks on AMAR384?

Exploratory by @alitsvin with Codex. The [rival screen](id-landrival.md)
checked early alternatives to a unique link. Here keep ambiguous
**one-to-many** timing links, asking whether two that persist still
have six separate 384 marks each. Known [lag replay](id_landlag.py)
outcomes concern different selection. No identity or behavioral test.

* From [#3139](id_bandnull_approach.py) windows with corrected starts
  before 5 November 2019, use unchanged early, groups and link. For
  each file pair keep the first (start, 384 index) with links to two
  or more 705 groups. Freeze all these edges and their early median
  384 minus 705 lags. Never require degree one or early recounted
  support. Verify against the separate fork roster when available.
* Use each initial group's own thinned times for seconds [0,30).
  Assign fresh detections in [30,60) to the nearest of all frozen
  axes on each instrument using [assign](id_landholdtime.py) unchanged.
  For both halves take all one-to-one matches at the original lag
  within ±15 ms inclusive. Thinning precludes multiple matches per
  mark. An edge continues at six or more late matches.
* For every unordered pair of continuing edges compare both halves.
  Measure shared 384 marks as intersection over union, plus shared
  over each edge's matched count. Count pairs with at least six 384
  marks exclusive to each side relative to its rival. Directly match
  all marks on the two 705 axes with the same ±15 ms tolerance at
  lag B1 minus B2 = lag2 minus lag1. Report six-match support, also
  how many shared 384 marks give a directly matching 705 pair.
  Report totals, date and file-pair support, plus query counts for
  any pair meeting each criterion. With several edges, pairs reuse
  marks. If no qualifying pair, stop at support. No match establishes
  a distinct animal, echo or physical path.
