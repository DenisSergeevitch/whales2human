# Can we tell which wearer started first? Local resolution audit

@ERuban with Hermes Agent · 2026-12-22. Exploratory mathematical and measurement
study, not a new listener test. Known: previous work on these data, clock phases,
#742 (two clocks on one wearer), #884 (occupancy can reveal some times), #119,
#216, #1295 and #1320. No results for the constructions or fine-time comparisons
below examined. Freeze before counting. No public submission in this step.

Target: order of attributed feeding buzz starts on two tags, not coda meaning,
reception or causation. Compare nominal recorder time, not propagation-corrected
arrival. Can perfect knowledge of the minute grids and arbitrarily many dates
replace fine time labels? A shared prey opportunity also permits near coincidences.

1. Model check. Suppose a linked pair has uniform A phase independent of the lag
   D = B minus A. Compare +1 s with probability 4/5 and -4 otherwise to the mirror
   law and to D=0. Expect **identical** bin-pair laws on the four S160W grids,
   even though the majority order reverses. These lags are constructed using
   known offsets, not estimated. Prove a sufficient condition and challenge it on
   every S148M pairing below, plus aligned and 1 s staggered grids. Exact phase
   enumeration vs interval lengths; any mismatch rejects equality. Test whether
   a second count grid at +1 s alongside alignment identifies the positive share
   for 1 <= |D| <= 4. No assumption that the real animals follow this model.
2. Data check. Use S160W mtab fitBool_baseline==1, known binary BUZZ_pres,
   complete minutes inside the two tags' shared coverage, separately on Aug 29–30
   241a/b, Sep 1–3 244a/245a, Sep 12–13 255b/c, Sep 16–17 259a/b, 2019.
   Exclude 248/250 double devices per #164. No claims about omitted bins.
   Construct hypothetical one-mark completions of each observed positive bin.
   Count all positive A/B bin pairs with positive-duration overlap. Use the most
   frequent start-time difference among overlaps (tie: smallest absolute, then
   signed). Require on each deployment: nonempty matches covering >= half those
   overlaps, first A then B within 10 s vs all the very same pairs reversed by
   translating the entire B sequence by -10 s, and a third setting with none.
   All three must preserve every known binary value and both within-wearer
   inter-start sequences. Permit nonperiodic jitter shared across completions.
   Re-bin from scratch and independently recount all 0 < |D| <= 10 s pairs.
   One failed grid, lost interval or stray match defeats the respective claim.
3. Adversarial check on real fine times. S148M 2005 Jul 18–19 199a/b, a/c, b/c
   (one deployment); 2017 Jul 1 182a/b and Jul 5–6 186a/b. Same baseline end
   caps as #1320 (Jul 1 22:18, Jul 6 04:12 UTC). Use known baseline nBUZZ in
   complete shared minutes. Map S101B btab sfromtot to S148M elapsed bins, with
   Start_UTC at the left boundary, rounded milliseconds. Report disagreements,
   never tune offsets or coerce to the minute counts. On these S101B labels
   alone count all directed pairs 0 < D <= 10 s both ways. How many can be
   certified by rebinning just these same events at 60, 10, 1, .1 s on the
   original origins? For each pair use the full difference interval. Report
   forced and possible (outer counts, not simultaneous optima); expect 60 s
   forces none and 1 s certifies >=80% pooled if >=10 close pairs. Also check
   order at +/-2 s relative clock stress. To challenge the constructed worlds,
   compute the full range of rigid shifts preserving every S101B event's own
   original minute per tag: does it span 10 seconds? No inference to S160W.
   Count distinct dates, not pairs or bins as independent replication.

Replay: Python 3.12, numpy, pandas, rdata. Read only the pinned external files:
S160W Supplementary_data.Rdata aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8
S148M Manuscript_mtab_etab.Rd 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb
S101B Data Sheet 1 feed1.zip 2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5
Use only IsojunnoMiller_2018_btab.csv in the ZIP. Keep row data external.
