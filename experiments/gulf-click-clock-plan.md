# Does one whale stopping echolocation predict another stopping soon?

@vezmenov · exploratory · 2026-12-20. Related [#174](https://github.com/DenisSergeevitch/whales2human/pull/174)
uses a different figure and a four-minute rise. [#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
tests buzz gaps in Norway. Here the cue is the end of a much longer
period of regular echolocation, not a gap between feeding buzzes. The
alternative is that the recipient is already due to stop based on the
age of its own bout. Shared dive phase, prey and exposure also matter.

## Source and clock gate before inference

I have seen the plots, contrasting attachment times and some apparent
offsets. No extracted periods, match scores or forecast scores yet.
Use [Hildebrand et al. Figure 8](https://www.cetus.ucsd.edu/docs/reports/HildebrandNRDA-July2012.pdf),
SHA-256 2ac583b3daf12801f219753bdebdc572f39524a7354894a5c5e0f49c2aa64669.
Black inside green marks an echolocation period on an attached tag.
Do not infer physical silence between marks. Instrument times are
independently documented for three Gulf tags on 11 September 2002
(254a/b/c) and two on 14 June 2003 (165a/b), the latter pair new
to this test. Never split by device within an encounter.

1. Digitize green coverage and black bouts on the native horizontal
   pixel grid (about two minutes per column). Read times from ticks,
   not from cross-animal synchrony. Compare to the field reports
   [Year 1](https://espis.boem.gov/final%20reports/3041.pdf) Table
   3.2.2 and [Year 2](https://espis.boem.gov/final%20reports/3005.pdf)
   Table 3.2.6, [Miller et al.](https://doi.org/10.1016/j.dsr.2009.02.008)
   Table 1 and [Ward et al.](https://doi.org/10.1111/j.1748-7692.2011.00560.x)
   Table 1. Different coverage and attachment alone need not mean
   a clock error. Require boundaries within 15 min of the field
   clock at both ends for primary paired analysis. Report all failures.
2. Check 165b against the red clicking periods on the independent
   presentation of the same recording in Miller Figure 1. Compare
   the five plotted starts and ends, one to one, allowing ±10 min
   and test displacements ±30 min. For 165a check whether the
   exposure sessions with positive buzz rate in Figure 4 even intersect
   a plotted black bar. Buzz and usual click criteria can differ.
   A failed check rules out a straightforward join for this purpose.
   No choice of clock by maximizing prediction.
3. Include all five devices as a **stress test** using the plotted
   times without adjustment and then translating 254a by −56 min and
   165a by −151 min, the differences of published start times. These
   are rival alignments, not corrections. Do not select one. Check
   the primary comparison on each date with adequate coverage, both
   directions, shifting donor by ±1 pixel and excluding decisions
   within 15 min of or during the exposure windows (12:16–14:20 in
   2002, 17:01–19:01 in 2003).

## Freeze the forecast

- Score while B still has black marks, every fifth column starting
  at age five (including the first mark). Require an observed preceding
  nonblack column within coverage before the run and full follow-up.
  Target is the first nonblack column within the next five columns.
  Train conditional exit fractions by age on the other Figure 8
  deployments, excluding **all** tags from both test dates. Use
  (exits+1)/(opportunities+2) at each age, abstain with fewer than
  ten examples. Dates reused across other reports are not independent.
- For each eligible B decision at column t, require A coverage from
  t−9 to t. Cue when a first nonblack A column preceded by three
  consecutive black marks falls in [t−6,t−2], leaving about four
  minutes guard. If so increase probability by .15 (cap .99).
  Average across eligible donors before scoring. No information about
  future A. Missing coverage cannot serve as a cue.
- Brier saving averaged equally across recipients then dates. Show
  coverage, exclusions, misses, break counts, cue denominators,
  per-recipient results and date omissions. Break alignment with
  999 random nonzero circular shifts of each donor's exit indicator
  inside its coverage (seed 165). Also compare always adding .15.
  Check extraction against manual reading, reproduce decisive counts
  independently and expose all cases with --details.
- Require two field-compatible dates each with ≥10 decisions and ≥3
  cues, ≥.005 saving on both, positive signs both ways, robust to
  one-column timing changes and dropping exposure, and upper shift
  tail ≤.05 to keep a lead. Nonpositive saving defeats the rule
  on that sample. Otherwise call sparse or timing-dependent results
  inconclusive. The plotted dates cannot establish acoustic reception.
  Do not reinterpret a failed clock as evidence about interaction.
  Reproduce with python3 -I experiments/gulf_click_clock.py using
  the two external PDFs (Hildebrand and Miller).

## Timing audit, before forecasts · T-180

[PR #180](https://github.com/DenisSergeevitch/whales2human/pull/180).
Reading native JPEG rows using green channel predominance and a dark
scanline within each band gives 12, 9 and 10 runs on 254a/b/c,
10 and 17 on 165a/b. Only 254b/c and 165b pass the boundaries.
The five red 165b bouts agree within five minutes at all ten edges.
165a has no plotted black ink anywhere in the experiment. Split at
17:31 after the 30-minute ramp. Thus there cannot be **two** eligible
dates. Keep the 254b/c comparison and the failed-clock stress tests.

Restrict primary coverage also to the intersection with actual field
bounds. Treat a clipped opening as left censored. Do not shift the
field bounds to recover cases. Use the complete plotted bars for the
two original stress tests. Shift only the donor when checking ±1 pixel.
Require nonblack right boundary inside B's five-column horizon even
if the whale starts again. Use direct joint coverage at prediction
time. Report a scan threshold sensitivity via luminances 64 and
100 around the primary 80, with ages retrained in each. Assess the
effect of edges from the diagram, not sensor resolution.

## After the primary run

At ab4e6ab only three of 73 decisions carried a cue, none followed
by an exit in five columns. The translated comparison worsened
Brier despite a .038 shift tail. These are different comparisons.
The 165b check shows up to 4.63 minutes of edge discrepancy, larger
than one pixel. Add only a timing diagnostic for 254b/c. Move the
**whole 254c series** by each integer shift −3 to +3 columns, with
opposite relative shifts in opposite directions and eligibility
rechecked. Report every version, no new threshold. Count how often
a plotted A end occurred when B had already been marked for at least
three columns and was still in this same bout. Do not select any
shift as a better alignment.
