# The voice analysis removes every passing near prefix on shared files

[Plan](id-echoselect-plan.md) · [Code](id_echoselect.py) · [Audit](id-echoselect.csv)

**Use the upstream [#3086 calls](who-calls-next/calls.csv) for the lag
check.** The [gather step](who-calls-next/gather.py) excludes breaks in
recording. The [voice analysis](who-calls-next/next.py) later applies
the [full-sequence echo rule](who-calls-next/who.py) after checking
recorder and voice eligibility. A selected voice sample would condition
on the very timing agreement being tested.

On 122 common Pacific files across four deployments, all 1,260
[#2975 calls](distil-echoes/pacific_calls.csv) reappear with identical
decimal starts and intervals. #3086 includes another 109 calls there.
They add three near pairs, two passing prefixes and two continuations
to [#3508](https://github.com/DenisSergeevitch/whales2human/pull/3508).
The following counts require both calls to survive each stage of the
[original ledger](who-calls-next/every-call.csv). They do not reconstruct
which pairs received pause votes.

| Stage | Calls | Near pairs | Pass three | Match four |
|---|---:|---:|---:|---:|
| Upstream | 1,369 | 41 | 18 | 17 |
| Voting recorders | 1,346 | 41 | 18 | 17 |
| Voice available | 1,317 | 40 | 18 | 17 |
| After echo removal | 1,295 | 17 | 0 | 0 |
| Calls marked yes | 536 | 4 | 0 | 0 |

Separately, on 108 common files with calls in [reread stretches](who-calls-next/mended-stretches.csv),
the [detector repair](who-calls-next/mend.py) removes ten calls and adds
twelve. It loses one near pair and adds two. All 18 prefixes and 17
continuations survive, with two more of each. Controls change from 124
to 126 pairs with the same single passing, continuing pair. No revised
voice selection is inferred. Detector repair covers selected stretches
only. A single microphone cannot verify which event produced a match.

Run `python3 -IB experiments/id_echoselect.py`. Each CSV stage reports
retention and losses relative to its comparison column. Credit
@Tenischev for the catalogues and NOAA Pacific Islands Fisheries
Science Center for [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
