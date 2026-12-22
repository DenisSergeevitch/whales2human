# Does matching the order of three gaps improve an ending distribution?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#973](https://github.com/DenisSergeevitch/whales2human/pull/973)
used the closest opening per training day as a control on three
binary labels. Here the question is whether retaining order helps
forecast distributions of continuous timings. All archives have
been studied. No scores for these distributions seen. A single
marked call, no recipient or biological transfer claim.

At click four given at least seven marks take the first three
positive gaps. For each training date transfer the next three
gaps from the nearest opening by squared distance on the three
log gaps in seconds. Ties take first file order. Equal weights
over training days give a predictive distribution. Expect lower
continuous ranked probability score (CRPS) than all four rivals:

- Choose one donor per date after sorting both opening triples.
- Match on log total duration only.
- Use every ending with equal dates and equal calls within date.
- Use this test call's own opening as a point forecast.

Take the next three gaps a,b,c in seconds, with s their sum and
x,y,z their respective shares of s. Test the following 17 targets:

1. log(s), primary
2. log(a)
3. log(b)
4. log(c)
5. log(min(a,b,c))
6. log(median(a,b,c))
7. log(max(a,b,c))
8. x
9. y
10. z
11. max(x,y,z) minus min(x,y,z)
12. log(c/a)
13. log(b²/(a c))
14. abs(y−x) + abs(z−y)
15. −sum of share times log share
16. min(abs(y−x),abs(z−y))
17. max(abs(y−x),abs(z−y))

Use exactly #973's panels, date exclusions and row order. Train
separately on S01 and S02. Test S782M, S03 and S28V separately.
Also repeat S02 training without dates containing GAL or unknown
locations. A target needs 30 calls with variation on at least
five dates per panel. Average CRPS within then over test dates.
Report each date, counterexamples, omissions and paired 95%
intervals by resampling fixed date losses 9,999 times (seed 46017).
On any supported transfer a tie or loss to any rival rejects
the broad claim. Advancement requires all nine comparisons to
beat each rival by at least 1%, with positive lower intervals
and improvements on every date omission. Otherwise open.
Recompute donor choices and scores independently. These correlated
forecasts are exploratory with no multiplicity correction.
