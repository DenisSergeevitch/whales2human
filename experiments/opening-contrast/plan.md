# Is EC1’s reversed opening share mostly a contrast with 1+1+3?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
reports that longer EC1 codas have a larger first-gap share (+.29),
against negative values elsewhere, following @kviz781’s
[#4465](../../theories/current/s02-ici1-share-vs-duration.md).
The prominent EC1 rhythm 1+1+3 has two long opening gaps. Does that
contrast account for most of the positive sign even after crediting
click count? I know the parent table, the Pacific pairing result
[#4650](../pacific-opening-share-pairing/README.md) and several
within-1+1+3 studies including #5789 and #4825. These scores are
different from testing gap order inside one rhythm. All dates spent.
Types themselves draw on timing. The aim is descriptive accounting.

## Fixed data

Reproduce the parent daily mean over EC1 from Sharma, Gero and colleagues’
[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv,
Project CETI and DSWP commit 7228c8eed2cc27ddd23b74c51aeccec9d762389e,
hash checked. Use 4–10 clicks, n−1 positive gaps, both date separators
day first. For reproduction sum with NumPy floats as in #5808.
For the primary calculation drop the second views from @lemonleks’s
[#3074](../../tools/coda-pairs.csv) (click_twice else higher CSV line),
codaNUM2018 5734, 6574 and 6754, and any used gap below 15 ms.
Use exact printed decimals for totals, exact fractions for shares,
ignore padding. Keep the remaining labels including noise, then repeat
excluding names containing NOISE and ten-click rows (at the table cap)
together. No ordering by coda number, identity, listener or attachment
claim. Some recordings shared with S19A. No training or test split.

## Attribution fixed before scoring

Within each date with at least eight rows take centered midranks X,Y
of the opening gap divided by total and of total itself. Divide every
cross-product sum below by the same product of their Euclidean norms.
Drop dates with either norm zero. D is the full sum X·Y so normalized,
the daily Spearman correlation. For a partition G let B(G) denote the
part between cells, sum of size times cell means of X times means of Y,
similarly normalized. Define N by click count, T by five-click CodaType
1+1+3 versus every other row and NT by their intersection.

Credit to T is H = [B(T) + B(NT) − B(N)] / 2, its marginal contribution
averaged over the two possible orders. N gets the complementary share
of B(NT). A label with the same frequency can earn credit just by
being limited to five clicks. Subtract the exact expected H under
uniformly reassigning T among fives separately within each date,
keeping ranks and frequency fixed. Use the first and second inclusion
probabilities of a simple random sample. This is an accounting control,
no exchangeability or inference of causal influence.

Average dates equally. Ask for D positive and corrected credit at least
half of D overall, in 2005–2012 and 2014–2016 separately, under each
single date removal and on the pooled stricter screen. Otherwise
retire this stable majority account. Also remove all T rows and rerank
daily using the same eight-row rule to see the actual change of sign.
Print daily exceptions, denominators and omission ranges. Verify each
partition via within-cell residuals and the null via exhaustive
assignments on small cells plus a synthetic example.

Run `python3 -I experiments/opening-contrast/analysis.py DominicaCodas.csv`
with Python 3.12 and NumPy. No source rows redistributed.
