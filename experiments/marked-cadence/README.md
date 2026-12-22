# T-642 · Reproduce marked cadence and rotation

[Result and examples](../../theories/failed/marked-cadence.md) ·
[Frozen plan](plan.md) · [Decision record](record.md) ·
[Parent](../../theories/current/expected-turn.md)

## Run from the repository root

Used CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and curl on Linux.
Allow about 560 MiB outside the checkout. The first command below
creates a fresh input and output directory. With a Python 3.12
environment and curl installed, use the following shell commands.

```sh
D="$(mktemp -d)"
python3 -m venv "$D/venv"
. "$D/venv/bin/activate"
python3 -m pip install numpy==2.3.5 scipy==1.17.0
E=experiments/marked-cadence
python3 -I "$E/inputs.py" "$D"
python3 -I "$E/test.py"
python3 -I "$E/score.py" "$D" --details > "$D/dev.csv"
python3 -I "$E/score.py" "$D" --later --details > "$D/later.csv"
python3 -I "$E/check.py" "$D" --compare "$D/dev.csv" "$D/later.csv"
python3 -I "$E/test.py" "$D"
python3 -I "$E/bounds.py" "$D/dev.csv" "$D/later.csv"
python3 -I "$E/support.py" "$D" "$D/dev.csv"
python3 -I "$E/support.py" "$D" "$D/later.csv"
```

[inputs.py](inputs.py) verifies the files or fetches missing ones from
the pinned public GitHub revisions and the Elsevier download service
for Mendeley Data v2. It refuses to overwrite a changed file or fetch
into the checkout. For offline use, place originals under the same
names as in [inputs.sha256](../inputs.sha256) and
[recipient-pace.sha256](../recipient-pace.sha256). Only two CSVs and
the 13 primary tag files below are needed. Check the
[source terms and shared encounters](../../SOURCES.md#which-recordings-overlap).
No raw data, notebooks, models or case outputs belong in the PR.

[score.py](score.py) reports to stderr. Expect `panel verdict retire`
twice. The CSVs contain 599 and 115 opportunities, including **every
miss**. Columns u,v,w are S19A line numbers, header 1. Prediction
columns are log rates. Positive gain favors the update. Development
MSE .206702292 → .204145592, later .207759472 → .210205387.
[check.py](check.py) independently reconstructs triplets with rational
times, calculates explicit quaternion arcs and solves the ridge problem
by augmented least squares. It compares all 714 keys, flags, outcomes
and four forecasts to 1e−8. Both implementations are by Codex.
[test.py](test.py) runs five offline tests without arguments. With D,
it cuts all later marks and movement samples at **each** issued decision
and checks that the triplet, features, history, flag and screens are
unchanged. Expect zero differences. This conditions on supplied labels
and released movement estimates. It cannot remove future information
used in original annotation or sensor processing.

### Optional replay of the parent

Run in the same shell after the commands above. This uses a separate
alias for the identical retagged table. The parent's baseline, times,
panels and selection differ. Reproducing it checks the motivation.

```sh
cp "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/retag.csv"
python3 -I experiments/expected_turn.py "$D" --check-roles --details > "$D/parent-dev.csv"
python3 -I experiments/expected_turn.py "$D" --later --check-roles --details > "$D/parent-later.csv"
python3 -I "$E/support.py" "$D" "$D/dev.csv" --parent "$D/parent-dev.csv"
python3 -I "$E/support.py" "$D" "$D/later.csv" --parent "$D/parent-later.csv"
```

Expect 430/780 and 67/126 marked slots. Of our triples, 336 and 56
respectively have exactly the parent's three CSV lines. The later
gain in the parent was .000178678, comprising −.001982764 from marked
and +.002161442 from unmarked slots.

## Data and coverage

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant (2026), DSWP recordings. Revision `aab40e2`,
  `S19A/dswp-2014-2016-retagged-maor-2025.csv`. Use tag, REC, local
  role, focal and wearer labels, TsTo, click counts, gaps and pulse
  intervals. Discard supplied pairings and derived histories.
- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024)
  with DSWP and Project CETI, revision `7228c8e`,
  `S01/sperm-whale-dialogues.csv`. Use tag, TsTo and local role as
  a cross-check on the same recordings. No separate table redistribution
  assumed for either CSV.
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
  Use only `fs`, `head`, `pitch`, `roll` and `p`. File convention
  `S06/swYY_TAGprh10.mat`, except `sw16_134aprh13.mat` at 12.5 Hz.
  See [S90M](../../SOURCES.md#s90m-orientation-methods) for orientation,
  [SP3](../../SOURCES.md#sp3-attribution-methods) for attribution and
  [#244](../../theories/failed/vowel-move.md) for cross-tag offsets.
  All hashes are checked before parsing.

One view per encounter date. S19A mark spans below are first to last
onset, rounded out to whole file seconds, **not continuous coverage**.
The S06 column gives the last allowed sample time after buffering, with
index zero at time zero. Other same-day S19A tags are used only for the
source audit. They never add an independent opportunity. Source labels
and [other views](../../tools/encounters.csv), including S01, stay in
that date's split. S01 is absent for 103a. For 133a subtract 7446.3355 s
from S01 only, following the [clock check](../../theories/failed/recipient-pace.md#may-12-clock-check).
091 is excluded for unresolved timing. No partial dates enter a fit.

| Date | Tag | S19A span | S06 through | Other S19A tags and spans | Block |
| --- | --- | ---: | ---: | --- | --- |
| 2014-04-16 | 106a | 10000–31398 | 30624.9 | 106b 26934–27711 | A |
| 2014-04-24 | 114b | 3535–21879 | 23359.9 | 114a 24044–24045 | J |
| 2014-04-29 | 119a | 1975–4507 | 33439.9 | 119b 105–2637 | S |
| 2015-03-02 | 061b | 126–25087 | 26799.9 | — | A |
| 2015-03-19 | 078a | 408–9477 | 35569.9 | 078b 1939–13223, 078c 697–21327 | UNF |
| 2015-03-26 | 085a | 53–22551 | 34229.9 | — | UNF |
| 2015-03-31 | 090a | 607–33735 | 39735.7 | 090b 3273–32285 | UNF |
| 2015-04-07 | 097a | 485–689 | 26513.6 | — | S |
| 2015-04-10 | 100b | 96–19114 | 38162.9 | 100a 9493–10284 | J |
| 2016-04-12 | 103a | 3266–21828 | 44635.1 | — | unknown |
| 2016-04-24 | 115b | 49–237 | 9434.7 | — | A |
| 2016-05-12 | 133a | 287–20375 | 29905.7 | 133b 2449–16282 | J |
| 2016-05-13 | 134a | 14–473 | 26114.88 | — | J |

The first seven are development. The last six are the later panel.
All are [previously used](../README.md#which-recordings-count).
Exclude the entire test block from development training, including
the connected U, N and F units. 103a has no known identity and uses
all development dates for fitting. A voice number is local to REC.
We cannot rule out recurring anonymous callers.

## From clicks to forecasts

[events.py](events.py) rebuilds mark times in seconds from consecutive
positive inter-click intervals. It stops before an unavailable or
nonpositive gap. One annotated count reaches 54 but the table has
40 gap columns. The opening screen uses only the first three marks.
Check each against all other rows' reconstructed marks across that tag
through decision. Require adjacent intervals ≥10 ms and no competitor
within 5 ms. Long or overlapping streams can mask a click.

| Stage | Development | Later |
| --- | ---: | ---: |
| Reconstructed click marks on primary tags | 13,938 | 2,637 |
| Coda rows / excerpt labels | 2,462 / 101 | 490 / 39 |
| Incoming coda rows | 1,507 | 318 |
| Fewer than two previous starts of same role in REC | −223 | −81 |
| At least one wait outside 2–8 s | −408 | −63 |
| Prefix unsuitable | −38 | −12 |
| Competing click | −173 | −45 |
| Missing or out-of-bounds history | −13 | 0 |
| Too close to last issued return | −53 | −2 |
| Issued on / off beat | 352 / 247 | 72 / 43 |
| Missing follow-up on / off beat | 0 / 0 | 0 / 0 |
| Scored triples / distinct coda rows / excerpts | 599 / 987 / 54 | 115 / 189 / 21 |

No two outcome windows have overlapping interiors. Histories and
callers can recur. The regression and the scoring weights, the exact
time windows and the predeclared failure rules are in the [plan](plan.md).
The [record](record.md) gives the implementation choices and a history of
when each control was added. The reviewer can derive the errors from
the case CSVs or inspect one row by source line using [support.py](support.py).

## Which triples count?

[bounds.py](bounds.py) takes the two case CSVs in chronological order.
Each forecast occupies three consecutive coda rows in one local stream.
Within each connected group of overlapping triples, process each triple
in ending order. Either skip it or add it to a largest selection through
the last compatible predecessor. On equal sizes, add the numbers of
ways, take the extreme total gains and average in proportion to counts.
Independent choices of rows across components multiply the number of
selections. Divide total gains by the fixed maximum count on each date,
then give dates equal weight. No forecast is refit.

On the six later dates a second calculation ignores interval ordering.
Build edges for any shared source row, recursively include or exclude
each vertex, and enumerate all maximum sets per date. This checks
counts, minima, means and maxima. Split the panel into two groups of
three dates and count pairs of partial sums by binary search. Results
use the exported gains at 12 decimal places. Of 2,015,539,200 choices,
824,065,824 have positive G and 26,641,212 reach the greedy G.
Development G ranges from −.013147 to +.021008 with mean +.001707.
Possible selections need not be equally plausible sampling procedures.

## Limitations

The primary clock is the local tag's marked arrival time. S19A onsets
are printed to at most four decimals. That precision does not bound
error. There are no independent raw arrival, drift, filtering delay,
clipping or sound-path bounds. Moving the sensor clock by −0.2 or
+0.2 s gives G +.002216 / +.001931 in development and +.001085 /
−.005403 later. Using movement only through w−1 gives +.002022 and
−.006870. These are stress tests, not measured error limits.

- S01 agrees on the local role for 987/987 distinct development marks
  used in triples and 146/189 later, with the other 43 on 103a outside
  S01. Equality of reused labels cannot verify a second whale.
  The same-day full-gap screen flagged 45 development wearer rows.
  None entered a scored 20 s wearer history. The other tag's own-wearer
  label is a stronger check, though still retrospective.
  Unique matches to the final coda numbered 24 in development and zero
  later. All three links survived on 13, 1 and 7 triples on 119a,
  078a and 090a respectively. The 133b credits are blank. Use only
  [published offsets](../../theories/failed/vowel-move.md) for this
  check. Never transfer an animal's movement from one tag to another.
- A pulse-spacing screen against the previous wearer median placed
  392 / 58 final codas more than 0.10 ms away, 179 / 32 near and
  28 / 25 unknown. The far subset gives G +.006460 / −.004674.
  Even 20 of 40 classifiable wearer marks on 106a look far by this
  screen. A different pulse peak can change the reading.
- File-end and suspected release buffers cannot confirm attachment.
  In a post hoc check only 589 / 84 windows lie between earlier and
  later undisputed wearer marks. G is +.003133 / +.003407 there.
  Just two windows on 115b and one on 134a remain. This filter uses
  future availability and is excluded from all forecast decisions.
- Refitting after injecting −.10 and −.25 log units on beat gives
  context savings of 2.72% and 4.57% on development, 0.67% and
  3.48% later. This deliberately changes the outcome only. It does
  not model a population response or give a power guarantee.
