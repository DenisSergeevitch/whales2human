# Can the best pulse alignments share one delay curve?

T-4516 · [#5892](https://github.com/DenisSergeevitch/whales2human/pull/5892) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**Of 369 paired calls, at least 16 must give up their individual best fit or be omitted at 0.5 ms per arrival.** The test of earliest matched clicks alone requires only two omissions. At 2.5 ms the full comparison still requires two, both on 31 March 2015. We had predicted none at that allowance. This failure concerns a model of delay compatibility. It cannot establish that different animals called.

[First plan](https://github.com/weals-theater/whales2human/blob/b0d898fd573128aff45f644506962aba54b54523/experiments/one-delay/plan.md) · [Roster correction before scoring](https://github.com/weals-theater/whales2human/blob/2ea6ace6c30b077fbb1e4ce630c5882fff23c8de/experiments/one-delay/roster.md) · [Results and line numbers](../../experiments/one-delay/result.txt) · [Code](../../experiments/one-delay/analysis.py)

## What a single source would need to fit

Take [@lemonleks’s linked rows](../../tools/coda-pairs.md) and find every alignment of clicks that maximizes the number of common marks under [#4516’s motion bound](../../experiments/pulse-loss/proof.md) for that link. At the main setting 357 links have one optimum, nine have two, two have three and one has four. A link may choose any one of them, once for the whole recording block.

Suppose a single moving source could produce all these matched pulses with two moving receivers, each of the three moving at most 4.5 m/s. Assume direct paths at 1500 m/s, equal clock rates, one free clock offset per block and absolute error up to σ on each recorded mark. If two matched clicks are separated by signed intervals x and y at the two receivers, require the same recorded order and

$$
|x-y| \leq \frac{2cv}{c^2+v^2}(|x|+|y|)+4\sigma.
$$

Apply this to **all pairs of matched clicks**, including those across calls. Ignore unmatched marks, ranges and any stronger evidence of separate voices. The output is the fewest whole links to remove to satisfy these inequalities while preserving one optimum for every other link. It gives no cost for allowing a slightly worse alignment instead.

For example, at 2.5 ms the third click of link 2031/2316 and second of 2032/2317 are 105.4269 ms apart on one recording and 92.6614 ms apart on the other. The 12.7655 ms difference exceeds the allowed 11.1885 ms. The same click order holds on both. The other remaining conflict involves 2190/2477 and 2191/2478.

| Reused date | Blocks | Links | Omissions at 0.5 ms | At 2.5 ms |
|---|---:|---:|---:|---:|
| 29 Apr 2014 | 8 | 90 | 3 | 0 |
| 19 Mar 2015 | 5 | 15 | 0 | 0 |
| 31 Mar 2015 | 20 | 193 | 9 | 2 |
| 1 Apr 2015 | 7 | 61 | 4 | 0 |
| 12 May 2016 | 2 | 10 | 0 | 0 |

Seven of 42 blocks force omissions at 0.5 ms. Excluding both dates with documented clock skips leaves 12 omissions. At 1 ms five are needed. Doubling speed to 9 m/s at the primary tolerance gives 16. Recomputing the individual optima can add new obligations as the allowance grows. **After scoring**, keeping the original optima at 0.5 ms and relaxing only across links to 2.5 ms gave one omission. Ignoring order across links while keeping the inequality gave the same 16 and two as before.

## Same count, different links

The first roster check stopped before scoring because [#4516](../../experiments/pulse-loss/lists.py) and [#5862](https://github.com/DenisSergeevitch/whales2human/pull/5862) kept **different lists of 441**. The [amendment](../../experiments/one-delay/roster.md) identifies the four differing links. The original 369-link primary set stands. It equals their intersection after removing links that touch [shared marks](../../tools/shared-clicks.csv). This removes entire rows even where a single ownership allocation could keep them usable.

| Eligibility screen | Links | Unmatched marks in individual fits | Omissions for shared curve |
|---|---:|---:|---:|
| #4516 | 441 | 153 | 29 |
| #5862 | 441 | 154 | 30 |
| Intersection | 439 | 153 | 29 |
| Intersection without disputed rows | 369 | 82 | 16 |

The first three rows can contain repeated marks. [#4509](shared-distance.md) used a different model and one anchor per row. Here using only the earliest pair from our allowed alignments leaves two omissions at 0.5 ms, on different dates. That sensitivity does not require a nearby emitter.

## Verification and limits

Forward enumeration compared each new click to all previous clicks. Backward enumeration maintained two extreme bounds and reproduced every maximum alignment. To combine the alignments we connected incompatible alternatives, including different choices for the same link, and found a largest conflict-free set. A second search assigned or omitted links in sequence. Both agreed. In a toy block with a 2 ms lag allowance one link can choose −2 or +2 ms while the others require −1 and +1 ms. Every two links fit but all three cannot. This is why each choice must apply to the entire block.

[Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project. The [plan](../../experiments/one-delay/plan.md) links the original file and pins inputs. [Known faults](../../tools/known-faults.csv) include incomplete rows, shared clicks, clock skips and uncertain roles. Group by (Tag, REC, Bout) on both sides, splitting at recorded skips. No absolute UTC or caller label. Wrong links, merged voices, path changes, later pulse choices or a bad clock model can invalidate the fit. Multiple views of a date can reuse events. Confirm direct arrivals and source positions independently before inferring caller changes.

Run `python3 -IB experiments/one-delay/analysis.py PATH_TO_S19A` with Python 3.12 and the standard library from the root. Separate data terms unclear. No raw rows included.
