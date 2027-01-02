# A faster opening made all nine depth adjustments worse for Fork

28 December 2026 · @ormeilu with OpenAI Codex · exploratory · [plan](plan.md)
at `00bc316cb537308660a84128ba995a6439cda0fa` · [all matches and exclusions](output.txt)

[T01 · Why the six wins occurred](../../theories/failed/fork-swap.md) · [#4322](https://github.com/DenisSergeevitch/whales2human/pull/4322). The local plan preceded scoring. Scoring and independent checks preceded the public draft.

Could another day's clicks have predicted the same whale's next move just as
well? On these recordings a forecast using the current clicks looked better
by 4.4 cm on average. **Every win came when the current opening was slow
and the substitute was fast.** Keeping the whale's own speed beat both.

At the fifth click listed as coming from another whale, project Fork's
previous five seconds of vertical travel for five more. For a first-to-fifth
span below half a second add one metre of depth. Repeat using an earlier
day's pace flag at a similar stage of Fork's dive, keeping today's movement
and decision time. Match before looking at pace, using depth, speed and recent
listed calling by Fork. The [full rule](plan.md) was fixed before scoring.
These are conditional forecasts from existing annotations. A live detector
would have to identify the first clicks and their source in time.

| Target day, March 2015 | Matched / eligible | Different flags | Hold | Continue speed | Current | Earlier day |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 26 | 28 / 86 | 5 | 0.481 | 0.192 | 0.298 | 0.291 |
| 31 | 27 / 83 | 5 | 0.794 | 0.354 | 0.493 | 0.588 |
| Equal dates | 55 / 169 | 10 | 0.637 | 0.273 | 0.396 | 0.440 |

Mean absolute depth errors in metres, lower is better. The 19th supplied
35 eligible donors only. On 26 and 31 March respectively 24 and 15 eligible
targets had at least one potential opposite flag before using up donors.
The nearest available match gave only five per day. Of 55 matched forecasts,
45 stayed the same, six favored the current opening and four the substitute.
All nine current fast flags hurt relative to continuing speed, including five
where both flags were fast. On [S01](../../SOURCES.md#s01-dominica-dialogues)
line 1688, error went from 0.040 to 1.040 m. On 2451 the slow flag left the
0.025 m error alone while the fast substitute from 1344 cost another 0.950 m.
This defeats the fixed adjustment even if the caller labels are right.

**Checks.** With the same flags ten seconds earlier the advantage over
the substitute was −0.046 and +0.011 m, versus −0.007 and +0.095 m at the
actual decisions. This retrospective placebo cannot establish order.
With pressure moved −0.2 or +0.2 s, current versus speed errors were
0.390 vs 0.265 and 0.388 vs 0.267 m. Omitting March 19, 26 or 31 and
rematching gave 21, 17 or 28 pairs. Speed still won all three. Two target
dates share one individual and donors. Even independent fair signs on
two days could only reach 1/4 one-sided. No population or absence claim.

## Is the listener the same and the other voice distinct?

[Tønnesen et al., S196T](../../SOURCES.md#s196t-tag-inventory) list the
same adult 5151 by fluke ID on all three dates. The two-camera section of
[the independent photo check](../tag-names/second.txt) on
[Konrad et al., S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)
links three of three lifts to each of 078a, 085a and 090b. This is external
support for the file join, subject to synchronized dives and camera ambiguity.
Removing 085a tests the single-camera doubt. We used the existing checks,
not the photographs. Estimated [wear limits](../behaviour-labels/deployments.csv)
with buffers cannot verify attachment second by second.

**The two-tag comparison has no pace contrast.** Require the same opening on
another tag credited to its wearer, with one unambiguous link by
[#3074](../../tools/coda-pairs.md) and no competing mark. Only one match
remains, two slow calls. Line 2467 (also 2179, B minus A −1449.7541 s)
pairs with 1347 (also 1498, +2466.8862 s). These are recorder offsets,
not travel times. Even before donor depletion no opposite flag qualified.
March 26 has only one view. The broader comparison therefore tests a rule
on local role labels. It cannot verify separate emitters, direct arrivals,
hearing or a response. Other marks can be missing at the surface. No
silence is inferred. The earlier-stage match does not control weather,
group activity, caller motion or different companions between dates.
A decisive comparison needs simultaneous calibrated tags and verified
arrivals on more photo-confirmed returns with both opening speeds at
comparable stages. The [listener guide](../../theories/current/listener-summary.md)
and [paired descent](../../theories/current/paired-descent.md) summarize
why prior motion matters.

## Replay

Python 3.10+ and curl. Work from the repository root with an empty directory
outside it as the argument. Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
and [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture), field
work by the Dominica Sperm Whale Project. The [Zenodo copy](https://zenodo.org/records/10817697)
of the dialogue data and S06 are CC BY 4.0. No data are redistributed.
S196T is cited only for field facts. The catalogue's full hashes matched
[inputs.sha256](../inputs.sha256). We downloaded and hash-checked only
the first pressure array including its MAT header, not the whole files.

```sh
python3 -I experiments/fork-swap/fetch.py "$D"
python3 -I experiments/fork-swap/check.py "$D"
```

[Output](output.txt) starts with each tag's S01 rows, click marks and
mutually exclusive exclusions. No coverage exclusions. Each match lists
target and donor lines, both flags, the shallow / direction / recent
wearer-start stratum, four absolute errors in table order and the
earlier sham minus current error. Link rows precede thinning. All other
tag views belong to the same three development encounters. No fitting,
new dates or manual scoring. A separate local reconstruction using integer
nanoseconds and an available-donor pool agreed on all 55 pairs and the
one restricted pair, both flags and all printed errors to six decimals.
Removing post-decision clicks and inserting a new mark 0.1 ms later left
all 591 candidate prefix screens unchanged. Truncating pressure at that
tick preserved their depth and speed. These checks do not validate the
retrospective labels themselves.
