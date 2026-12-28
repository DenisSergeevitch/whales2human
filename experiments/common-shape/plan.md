# Can one rhythm account for a whole run after a missed click?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory. In [T-3592](../../theories/failed/coda-transition-irreversibility.md)
many neighbouring types differed by at most one click. A counting error
could also link adjacent lengths in [T-2617](../../theories/failed/day-style.md).
Here we give **each** annotation a free tempo and up to one missing
internal click. Does one ordered template fit the whole run, even where
every pair separately fits one? A run is part of a recorded list. No
labels, assigned speakers or relationships between them are predicted.
There is no forecast time, listener, behavioural horizon or progress claim.
See the [choice guide](../../theories/current/coda-choice-summary.md).

## Test before scoring

Represent each row by cumulative intervals from zero divided by their
sum. The template has L clicks from 0 to 1 separated by at least .005
in these units. Endpoints are exact. Each observed internal position must
lie within .02 inclusive of its assigned template click. Repeat at .01
and .05. These are stress tests of shape, with no measured error rate.
Use exact decimals as rationals. Each n-click row requires either L=n
and all marks in order or L=n+1 and exactly one internal mark absent.
Use a common L throughout the segment. No penalty for missing clicks.

Within each block count the fewest cuts yielding contiguous segments
meeting each rule, summed over blocks with no charge at block ends.

* P allows each pair inside a segment its own template and omission
  choices. J requires one template and one consistent choice per row.
  Predict **J > P** in the Mediterranean at .02 and after deleting
  any one recording date. Failure anywhere retires that prediction.
  Other tables and widths cannot rescue it.
* Also report the number B of individually incompatible neighbours,
  the minimum without omissions N and the minimum E if **every**
  row must miss exactly one interior click. Check B ≤ P ≤ J ≤ min(N,E).
  Counts describe the required number of changes. Different boundaries
  may achieve the same minimum.
* Among neighbours differing by one click count how often an interior
  omission fails and how often even either edge fails as well.
  For an omitted last click let the shorter row span [0,c] on the
  longer template. Anchor its endpoints to 0 and c and multiply both
  its internal positions and tolerance by c. Allow any c with
  (n−1)·.005 ≤ c ≤ 1−.005 for n shorter marks. Reverse both rows
  to check a missing first click. This edge check only concerns pairs.

For a row one click short, observed index i maps to i or i+1 with
nondecreasing binary offsets, starting at zero and ending at one.
Each mapping imposes bounds on template coordinates. A lower bound at j
plus .005 times k−j cannot exceed any upper bound at k ≥ j. Forbid each
conflicting pair of choices by one Boolean clause. Test satisfiability
and reconstruct a feasible template. For the edge check these same
inequalities are linear in c. For cuts take the longest feasible prefix
and repeat. Prove both rules, check against direct omission enumeration
on small instances and against an independent search with dynamic
programming on the observed blocks. Check reversal invariance. Any
disagreement stops interpretation. Synthetic check already known
before scoring, three three-click rows with internal positions .25, .50
and .75 each fit in pairs but together need one cut.

## Reused inputs

No new held-out encounters. We have seen the prior studies, the archive
schemas, row totals and examples, and worked with the Dominica records.
No new shape comparisons yet. Read only these CSV versions.

* [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al.
  and the Balearic and Hellenic surveys, 2026,
  SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
  Use consecutive catalogue numbers in increasing integer codanum order,
  splitting at any gap or change of file or calendar date (year, month,
  day). Drop and break at the [33 copies](../mediterranean-repeats/README.md),
  numbers 135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092,
  3095, 3096, 5917 and 6101, at 22 July 2005 (possibly sorted,
  [T-1852](../../theories/current/coda-order-reversibility.md)) and at
  any codacontam other than clean. Use nclicks.
* [S03](../../SOURCES.md#s03-galapagos-codas), Beguš, Galápagos,
  `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
  Same consecutive integer codanum rule, split also on any date change
  (YYYYMMDD). Infer n from the populated interval prefix. Use no spectral
  labels. Both catalogue tests concern listed neighbours only. Emission
  order, file continuity in S03 and caller identities are unknown.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al.,
  Dominica Sperm Whale Project aab40e2,
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  [One tag per date](https://github.com/DenisSergeevitch/whales2human/pull/3974),
  sw followed by 106a, 114a, 119a, 061b, 078a, 085a, 090a, 091a, 097a,
  100a, 103a, 115b, 133a and 134a. Use nClicks. Sort by TsTo within tag,
  split at REC changes. Omit a tag with missing time. Drop and break at
  tied starts, invalid intervals or Focal outside 0.0 and 1.0. Before
  filtering by role reconstruct all click times in each remaining block.
  Flag both rows if any marks differ by ≤2 ms across rows. Drop and
  break at those rows, then keep only Focal 1.0, allowing intervening
  0.0 rows. Split at successive retained onset gaps over 10 s or when
  the next start is at or before the preceding last click. Omit sw090a
  and sw091a as one date unit across midnight. Repeat without sw061b,
  sw119a, sw090a and sw091a together for
  [lost marks](../../theories/current/ending-sound.md) and disputed roles.
  This is one annotation label, never evidence of a single whale.

Use ICI1 onwards in seconds, requiring exactly n−1 consecutive finite
intervals of at least .015 s, trailing zeros or blanks only, n ≥ 3 and
each normalized interval ≥ .005. Drop and break on failure. Keep
singletons. Require unique catalogue numbers and valid calendar dates
for both catalogues, stop on failure. Report coverage, exclusions and
counts by date. Leave each date out as a unit, never pooling tables.
Gaps imply no silence. A change can also reflect interleaving, missing
rows, extra marks, deformed tempo or movement of a boundary. A fit
cannot distinguish a lost click from a real difference in production.
The next test needs independent raw marks for the same sequences.
