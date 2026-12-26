# The small benefit of agreement disappears without 5722

[Plan 410c7a286](id-calfconsensus-plan.md) · [Date and label counts](id-calfconsensus-days.csv) · [Precision and omissions](id-calfconsensus-summary.csv) · [Code](id_calfconsensus.py)

Requiring the same nonempty suggestion from the other calls that day
and the query alone gives three extra correct names with daily updates,
two with a frozen season. The comparator takes the same number of
peer suggestions **each day** by smallest distance relative to the
template radius, including unscored calls. **Neither schedule passes
the planned omission test.** Both routes share the name model and
predicted type. Agreement does not independently confirm the source.

## Same 3,696 queries in 2007–10

| Schedule and rule | Offers | Correct | Wrong named | Wrong pooled | Unscored | Named precision |
|---|---:|---:|---:|---:|---:|---:|
| Daily peer |265|95|63|0|107|60.1%|
| Daily agreement |200|66|44|0|90|60.0%|
| Daily ranked |200|63|46|0|91|57.8%|
| Frozen peer |246|66|49|1|130|57.4%|
| Frozen agreement |214|59|37|1|117|61.5%|
| Frozen ranked |214|57|38|1|118|60.0%|

Daily agreement covers 5.41% of all calls and retains 66/95 correct
peer suggestions. Frozen agreement covers 5.79% and retains 59/66.
Agreement and ranking share 190 of 200 offers daily and 207 of 214
frozen. On first raw labelled days agreement gives one wrong suggestion
versus four ranked under each schedule. The unknown cases are substantial.
With zero-ID and 59871 offers unresolved, agreement precision across
all offers ranges from 33.0% to 78.0% daily and 27.6% to 82.2% frozen.
Neither 6070 nor 6068 was in the gallery, so any pooled name is wrong.

## Dependence and coverage

Omitting one evaluation day preserves a lead of two to four hits daily
and one to three frozen. Removing all queries labelled 5722 leaves
53 versus 53 daily and 49 versus 49 frozen. Removing 5563 instead
leaves frozen agreement with 36 wrong named offers versus 35 ranked.
Name omissions follow selection, so remaining budgets differ by
−4 to +2 daily and −3 to +2 frozen. Across all name omissions the
named precision difference remains positive, sometimes by only 0.15
percentage points.

The 420 cold-start queries in 2005 add no frozen suggestions.
Both daily selections give the same 50 offers there, with 30 correct
and 20 wrong. The full daily comparison is 96 versus 93 correct on
250 offers each. The two methods agree too often to establish
reliable rejection on new speakers. A stronger test needs independent
encounters with externally identified callers where the routes
actually disagree.

## Replay

Use the Gero, Whitehead & Rendell [S24G workbook](../SOURCES.md#s24g-identity-cues).
These reused daily batches can include later calls. The program
checks local calfseason (70d11c02e) counts and independently verifies
ranking by squared ratios and counts of preceding candidates.

```sh
python3 -IB experiments/id_calfconsensus.py ../inputs
git diff --exit-code -- 'experiments/id-calfconsensus-*.csv'
```
