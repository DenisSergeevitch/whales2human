# How much did the opening forecast need to know about the ending?

27 December 2026 · PR [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) · @rocketmandrey with OpenAI Codex · audit of
[T-737](../../theories/current/wearer-join.md) by @Takexito ·
[Plan](plan.md) at `8bd7936ae` · [Detailed output](output.txt) · [Verification](verification.txt)

**A future click can change the original forecast inputs. The gain from
another role's opening survives when its later clicks are hidden.** This
is an exploratory result about listed starts on 14 reused Dominica dates.
The annotations still tell us which clicks belong together and who is
credited with them. We cannot infer which whale listened or reacted.

## A counterexample with the same past

A coda is a short series of clicks. Suppose three were recorded at 10,
10.2 and 10.4 seconds. Just before 10.5, how could we tell whether that
series had finished? In the [original program](../wearer_join.py), the
recent-ending flag is 1 if those are all the clicks, 0 if a fourth comes
at 10.7. The same past gives two answers. This violates the
[planned check on later marks](../wearer-join-plan.md).
The original self-test moved a future mark to a later time. It left the
fact of a continuation intact.

The extra opening indicator itself uses only the start time. Both the
model with that indicator and its baseline use the ending flag. A shared
error need not cancel because each model learns its own coefficients.

## What was forecast

B is a local tag-wearer label, A pools other labeled calls. Imagine that
a B start was marked three seconds after B last finished. Among all waits
on that tag that reached three seconds, which one ended then? Repeat
this comparison at each actual return. The baseline knows elapsed time,
recent A activity and B's recent calling. The additional cue is an A start
in the previous second. A positive gain means more log probability for
the observed return, averaged over dates' held-out events. All tags on
a date were left out of training together.

The original included events exactly at prediction time. Stopping strictly
before it removes four of the 262 opening exposures. Then replace A ends
with provisional ones. Use each A row's latest visible mark, wait more
than 250 ms, and retract the decision if another mark arrives, following
[#3388](../../theories/failed/pause-prefix.md). The recent end flag changes
on 67 of 959 events and 5,020 of 100,565 entries including competitors.
For example, on sw061b the flag goes from 0 to 1 at the return from
S19A line 14 to 17, from 1 to 0 at 95 to 98 (header 1).

| Comparison | Log gain per return | Without 2 March 2015, refitted |
| --- | ---: | ---: |
| Original | +0.065432 | +0.047532 |
| Strict cutoff only | +0.061881 | +0.043959 |
| Strict, provisional ends at test only | +0.065178 | +0.046327 |
| Strict, refit with provisional ends | **+0.062882** | **+0.046726** |
| Same baseline, cue ten seconds earlier | −0.000890 | −0.003802 |
| Strict, both A end features removed | +0.062156 | +0.044877 |

The refitted baseline scored −3.868709 nats per event and adding the
opening gave −3.805827. The cue helped 330 times, tied ten and lost 619.
On sw061b lines 907 to 921, with no opening in the last second, log
probability fell from −2.31207 to −2.89718. Giving each date equal
weight yielded +0.065804. The refit gained on 13 dates and lost 0.082049
on 24 April 2014. The earlier cue won on that day. Its timing control
preserves the spacing of starts but can lose coverage near record edges,
and the shifted window sits inside the baseline's older activity count.

## Could another waiting time erase the gain?

Keep the original training fits and change only information available
when testing. Use one common wait from zero to one second. Each recent
end flag can change just once, when the wait reaches the largest age
among latest marks up to two seconds old. A latest mark over two seconds
old already qualifies under every rule. Updating equal ages together thus
covers **all** these choices. There were 21,914 distinct states. No delay
was selected for use in a new forecast.

| Test-side choices | 959 returns | Without March 2, 581 returns |
| --- | ---: | ---: |
| One waiting time | +0.058178 to +0.091004 | +0.040691 to +0.067976 |
| Different choice for every entry | +0.054626 to +0.094616 | +0.038540 to +0.070638 |

The second row even allows a single call to be treated inconsistently
at different comparisons. It optimizes each event's score while keeping
the same ending decision in both models at that entry. These are ranges
of attainable scores under fixed weights, not confidence intervals.
The [planned robustness test](plan.md#replace-endings-in-both-models)
passes. No bound here covers arbitrary retraining. On 31 March 2015
alone the common-wait gain spans −0.004607 to +0.015045. On 24 April
2014 even the best choice lost 0.061173.

## What still matters

- Of 3,933 rows on 23 tag views, 157 lack a role. Of 1,423 B rows,
  two lack an end, 363 fail duplicate screening, six are blocked and
  50 lack follow-up. The 1,002 waits include 43 censored waits. With
  equal weight for every candidate the original 262 cue events compare
  with 135.903 expected. March 2 supplies 378 of 959 returns.
- Flagging every [linked view](../../tools/coda-pairs.md) as well
  and excluding 154 A rows with shared clicks from all features gave
  +0.034731 against −0.000415 shifted on 957 events. This post-recording
  screen can remove genuine overlaps. It also shows that the exact gain
  depends on the annotation choices.
- [Post hoc check](plan.md#27-december-diagnostic-after-the-primary-score),
  planned in `19898638d`. The provisional method can credit a last visible
  mark on any of 12 incomplete A rows. Ignoring those rows only for end
  features removed **all 62** changes in the older count at returns,
  leaving 67 changed recent flags and +0.065612 gain. This uses hindsight.
  The first attempt to verify this diagnostic compared all onsets against
  a list restricted to complete rows. The corrected check uses all onsets
  in every arm. The primary output stayed identical.
- This still uses retrospective assignment, grouping, B ends, flagging
  and censoring. Missing marks do not prove silence. A may pool callers
  or contain echoes and overlapping clicks. The records alone do not fix
  acoustic paths, visibility to each whale, tag attachment, movement
  already underway or shared activity. Recurring whales weaken any claim
  of independent evidence across dates. See the [joining guide](../../theories/current/joining-summary.md#next-test).
  A decisive live test needs continuous new recordings, synchronized and
  independently assigned sources, detection timestamps and a baseline
  including the recipient's prior motion and calling.

## Replay

Use the two pinned tables from [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, 2026) and
[S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma and colleagues,
2024, Project CETI). Both reuse Dominica Sperm Whale Project fieldwork.
S01 supplies dates alone. Separate dataset terms are unclear. Only
derived summaries and line locators are included. The secondary screen
uses @lemonleks' [T-3074](../../tools/coda-pairs.md) links. No manual
decisions or model downloads. Run from the repository root, with an
external directory in `D`. Tested on Python 3.12.16, NumPy 2.5.5 and
SciPy 1.17.1.

```sh
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01/DominicaCodas.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
(cd "$D" && shasum -a 256 -c -) < experiments/wearer-join.sha256
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/join-end-audit/run.py "$D"
python3 -I experiments/join-end-audit/check.py "$D"
```

The [scorer](run.py) checks both input digests, reproduces T-737 and
prints `Decision: pass`. Append `--cases` to the first Python command
for local per-return tables. [The checker](check.py) shares the original
wait construction. It separately reads A marks in clock order, verifies
all prefix inputs in both panels, fits with SciPy and directly recomputes
the scores at each set's breakpoints. Individual log probabilities agreed
within 4 × 10⁻⁹ and pooled extrema within 10⁻¹⁰. Exhaustive enumeration
checked both entry-wise bounds in the 439 full-sample sets with at most
eight variable entries. These calculations verify the implementation
on the same observations.
