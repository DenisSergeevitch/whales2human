# Does order transfer when the latest call stays fixed?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

A planned response to the question in
[#4271](https://github.com/DenisSergeevitch/whales2human/issues/4271).
That report compares retrained models after shuffling all eight calls
or just the older seven. See also
[#475](https://github.com/DenisSergeevitch/whales2human/pull/475)
and [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111).
Codex read the issue and the public documentation and checked table
headers and date and numbering formats. The proposed scores have
not yet been computed. This is a new, much narrower prediction task.
It does not reproduce WhaleLM, evaluate its weights or assume what
the original paper shuffled.

## A contrast with a known zero

Train on other calendar dates in the same archive. In eight recorded
calls use the click count bands ≤4, 5, 6, ≥7. Predict the band of the
ninth. The bands cover long codas without fitting types or using the
date held out. The key C is the band of call 8 and the histogram of
calls 1 through 7. Among **observed** training histories with exactly
this key, would giving more weight to histories in similar order help?
Require at least two training dates and at least two distinct orders.
This restriction is on training support alone.

Give each matching training date unit mass split equally across its
windows with C. Add a half count to each of the four target bands.
Normalize to get the forecast B. For query q and training history i
let s_i be the fraction of the seven positions agreeing with q.
Calculate m, the weighted mean of s over the matching records before
smoothing. Multiply each record's mass by 1 + s_i − m and add the
same half counts to obtain the ordered forecast O. Denominators
agree. Report log2(O/B) for the observed target.

For any fixed training table averaging O over **all distinct orders
of the older seven in the query** gives B. Prove this and verify it
numerically on the field histories. Average log loss need not agree
because logs are curved. Evaluate that average exactly too. A gain
against a shuffled history can coexist with a loss against the
order-blind B. Quantify both parts on the same queries. No shuffled
history is treated as an observed transition. No model is retrained
on artificial sequences.

For comparison move the most recent call as well. Use all eight
bands as a histogram, and score agreement solely at position 8.
Repeat with matching dates and at least two training values for
position 8, including full enumeration of its possible values weighted
by multiplicity. Give both gains over their own blind predictions
on common queries too. Also show the older-seven contrast with
agreement only at position 7. These are descriptive controls.

## Two preselected panels

Reused data. Neither archive supplies recipients or certified arrivals.
No outcome, identity, future call type, place or group label selects
a training match. Use CSV with optional UTF-8 BOM. Require positive
integral counts, dropping any window with an invalid entry.

* Pacific [S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero,
  Rendell, Cantor, Weilgart and colleagues. Version 2 SHA-256
  `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
  Use complete ISO calendar dates, requiring the listed year to
  agree. Within each date, location and text prefix of coda_number,
  sort by the final decimal integer, taking every trailing digit
  including leading zeros. Require a prefix containing no digit,
  possibly empty. Trim outer whitespace. Remove unparseable numbers.
  Split at tied numbers by excluding all involved and breaking
  the run. Use nclicks. Call this **catalogue order**. There is no
  clock to establish a continuous encounter or even the right order
  across missing numbers. See
  [#1479](https://github.com/DenisSergeevitch/whales2human/pull/1479)
  and [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459).
* Dominica [S19A](../../SOURCES.md#s19a-retagged-deployment),
  Dominica Sperm Whale Project via Assayag, Gero, Paradise and
  Diamant. SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Parse Date in day, month, year order with slash or hyphen,
  translating מרץ and מאי to 03 and 05 before parsing
  ([calendar check](../one-day-two-names/README.md)).
  Keep the most frequent Tag per date, breaking ties lexically,
  chosen before scoring. Within date, REC and nonblank Bout
  order by TsTo in seconds then input line. Use nClicks.
  Require positive durations and strictly increasing starts.
  Require all eight earlier calls to have ended strictly before
  the ninth starts. Adjacent starts must be at most 30 s apart.
  Compare full input line numbers with [linked views](../../tools/coda-pairs.csv).
  Stop if a linked pair survives. A single recorder cannot rule
  out overlapping voices, echoes or omissions.

Within each run take all sliding nine-row windows. All same-date
views, bouts and places are held out together. S02 and S19A use
separate fits. These are retrospective splits of previously seen
collections. A test date may precede training dates. No interpretation
as a real-time prediction by a listener.

## Decision and stress tests

First average scores by test date, then equally across dates with
supported queries. Predict that older-seven order gains **at least
0.005 bits per supported query in each panel**, with positive means
after dropping any one test date and positive lower ends of 95%
intervals in both panels. This small threshold means one bit in
200 predictions. Require ≥100 supported queries on ≥6 test dates
per panel and at least 5 supported queries on each of at least
6 dates. If support fails, call it unresolved. If support suffices
but another condition fails, retire the joint prediction. Give
the gain assigning zero to unsupported queries too.

Use NumPy default_rng(4271) anew in each archive, sampling the same
number of test dates with replacement 20,000 times from sorted dates
with scores and reporting linear percentile endpoints (2.5 and 97.5).
This is variation of fixed test scores across dates. Folds share
training dates. Also fully rebuild the main comparison after removing
the largest date by number of eligible nine-row windows, earliest
at ties. Report ranges, the leading date's share and counts at each
filter. Compare the following separate refits with no new decisions.

1. In both sets use nonoverlapping blocks of nine from the start
   of each run, checking all nine offsets separately before
   filtering windows. Train and test at the same offset.
2. In S02 require consecutive numbers inside each window. Separately
   exclude June 1992 through April 1993 inclusive, covering a timing
   issue in [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399).
3. In S19A require strictly positive gaps throughout. Separately
   remove dates with selected tags ending 061b, 091a or 078c together
   for [known faults](../../tools/known-faults.md).

Check the score with a second implementation on every main query.
On artificial balanced training dates with the same bag and latest
band, test a target tied to exact order, independence and a reversed
effect. Show an example in which a shuffle penalty alone misleads.
Do not infer that this feature captures all possible order information.
Local repertoire drift, recording quality, social composition and
cataloguing can each carry across dates. A biological replication
would need new time-stamped encounters with coverage documented and
voices independently assigned. No raw records or sequences published.
