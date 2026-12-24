# Near-minimal a/i contrasts within one whale

@dshvedov with Codex · T02 · exploratory, no untouched dates. Read #58
(role switching), #168 (two-tag vowels), #244 (motion), #995 (support),
#1065 (depth) and #215 (spectra), including published results. Inspected
file definitions, hashes and headers, no pair counts yet. The question is
whether the same named wearer produces near-identical rhythms with opposite
spectral labels at comparable depth and posture. A change in the dive or
recording conditions could masquerade as an acoustic choice. Even a
successful contrast cannot establish a phoneme without evidence of function.

Use S19A, S58B, S182C and S06 on the same seven S01 development dates
2014-04-16/24/29 and 2015-03-02/19/26/31 (106a,114b,119b,061b,078a,
085a,090a respectively). Keep all views together. Use other tags on
those dates only for disputed-credit screening as in #58. No later or
uncertain dates, no train/test split or fitted parameters.

* Require valid focal credit, ≥4 clicks, no disputed credit, manual a/i,
  named wearer, known non-noise timing type, duration agreement within
  1 ms, clean first-three spectra (#215), and sensor coverage at onset
  (#58). Exclude competing marks within 2 ms of any click through the
  last click. Primary requires automated agreement too.
* Match opposite labels within tag, named wearer, REC, click count and
  timing type, starts at least 10 s apart. Require each gap within 10 ms
  and duration within 20 ms. Then require depth within 5 m and pitch
  within 15 degrees at onset. Report maximum number of disjoint pairs
  by date, stable row order. Check independently. Require ≥2 pairs on
  each of ≥3 dates to call this recurrent within the archive. Otherwise
  report a support gap. Show omission of largest date, exact equality,
  gap limits 5/20 ms (duration twice limit), manual only, and ≤120 s
  apart. Report closest examples and failures. Compare first-three
  log spectral RMS distances to same-label neighbors under the same
  calipers. Labels already use spectra, so this is descriptive.
* Secondary, within that primary matching, ask if another local role
  starts next more often after i. Use #58 at last click +400 ms,
  conditional on a valid next start within six seconds. Exclude turns
  underway, conflicts or missing follow-up. Require same previous role
  and same presence/absence of an earlier nonwearer mark in the preceding
  10 s. Compare a vs i by paired discordances and date, plus circular
  rotations of next-role outcomes within tag and type (999, seed 215).
  Require ≥23 discordances across ≥3 dates as a support screen inspired
  by #995, a positive difference after every date omission and above
  the shift 95th percentile. Otherwise inconclusive if underpowered,
  failed if supported. No claim about silence, an identified listener,
  direct arrival, intent or translation. Publish aggregate results and
  locators only. Run python3 -I experiments/minimal_vowels.py DATA OUT.csv.
