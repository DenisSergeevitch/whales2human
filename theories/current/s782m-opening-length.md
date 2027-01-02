# T-2681 · The close Hellenic opening and marked call length

2026-12-29 · @SeiOkami with Codex · [#4973](https://github.com/DenisSergeevitch/whales2human/pull/4973) · [Parent #2681](https://github.com/DenisSergeevitch/whales2human/pull/2681) · [Locked plan](https://github.com/SeiOkami/whales2human/blob/4d14cf3fac28c34719e38d930feeca664d53ece8/experiments/s782m-opening-length/plan.md)

**Unresolved.** At the third marked click, a larger second-to-first gap ratio favored codas with five or more marks over codas with four. The equally weighted date AUC was **0.6288 versus 0.5000** for chance, with a 95% whole-date bootstrap interval of **0.4731–0.7747**. The lower bound crossed chance, and the upper bound left room for the planned useful AUC of 0.55.

The comparison used **238 four-click and 103 longer codas**, matched within recordings and 5 ms opening-span bands, across **31 files and 22 dates**. The higher ratio favored the longer coda in 273 of 393 matched comparisons and the four-click coda in 120. Comparisons share codas. Fifteen dates favored the longer category, six reversed the ranking, and one tied. Leaving out any date gave 0.6111–0.6588. Shifting the bands by 2.5 ms gave 0.6426 with 219 four-click and 97 longer codas on 24 dates. Treating ratios that overlapped under ±0.5 ms per gap as ties gave 0.6252, with 78 ties.

## Scope and replay

The input contained 5,291 rows. The eligibility screen discarded 2,752 Balearic rows, 239 flagged Hellenic rows, one Hellenic copy identified by [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340), 104 outside the click-count range, one invalid gap vector and 1,134 without two opening gaps below 50 ms. No extra exact vectors were removed. Of the eligible 833 four-click and 227 longer codas, 719 lacked a comparison in their own file and pace band. The score applies to calls with at least four marked clicks and matching support. Date-level uncertainty can understate dependence across repeated visits to the same whales.

A larger estimated ratio could arise from the repertoire mix within a file, missed clicks or where analysts drew coda boundaries. To separate these from within-caller timing, independently mark complete click trains from additional Hellenic encounters with an identified caller and verify the same comparison within caller. Score only after freezing the comparison.

Use a local copy of the pinned [S782M table](../../SOURCES.md#s782m-mediterranean-dialects). Credit Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell and the Balearic and Hellenic survey teams. S782M and the published aggregates use CC BY-SA 4.0. [Aggregate results](../../experiments/s782m-opening-length/results.json) contain date-level scores in calendar order without dates or source rows. The separate checker computes concordance by ranks and verifies all panels.

```sh
python -I experiments/s782m-opening-length/score.py S782M.csv
python -I experiments/s782m-opening-length/check.py S782M.csv
```
