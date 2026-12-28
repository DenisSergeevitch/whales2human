# Which opening choices also match the ending?

@alitsvin with Codex. The [pulse prediction](presuffix-plan.md) fails.
On 206 disagreements, timing alone continued in 126 cases, pulse alone
in 13, both in 60 and neither in seven. Timing led on all four
contributing dates and after each omission. sw078 had no ambiguous
rosters. The smallest contributing date (sw133) had
four timing-only continuations.

| Selection | Picks | Fourth gap | All shared gaps | Equal length | Full | Mean rival full rate |
|---|---:|---:|---:|---:|---:|---:|
| Timing | 451 | 433 | 426 | 451 | 426 | 21.8% |
| Pulse | 420 | 329 | 284 | 411 | 284 | 32.5% |
| Same pick | 214 | 212 | 211 | 214 | 211 | 10.3% |
| Different, timing | 206 | 191 | 186 | 206 | 186 | 30.1% |
| Different, pulse | 206 | 117 | 73 | 197 | 73 | 55.5% |

Of 642 directed openings, 451 had multiple choices, matching [parent
support](prefix-support.csv). Pulse tied on 31. All nine unequal-length
pulse choices failed even on shared gaps. Full requires equal lengths
and every subsequent gap within 5 ms. Rival rates average the unchosen
fraction passing within each issued query. In 43 of 211 full agreements
at least one rival passed too.

[Code](presuffix.py) discards partner assignments before scoring. The
[#3074 pool](plan.md) still uses full timing and matched lengths, and
two directions reuse events. This favors compatible endings and cannot
validate identity or estimate field accuracy. A separate pool chosen
before later clicks would address selection.

[Counts and omissions](presuffix.csv). Run from repository root with
the [pinned inputs](plan.md).

```sh
python -IB experiments/ipi-trace/presuffix.py S19A/retagged.csv
```
