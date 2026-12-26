# T-1443 · Which type matches can change at fixed length?

[Result](../../theories/failed/wearer-heard-type.md#holding-both-click-counts-fixed) ·
[Plan at f0b56be5f](https://github.com/ormeilu/whales2human/blob/f0b56be5f4b066e4578dbb7bc3a3096083f1de35/experiments/type-at-length/plan.md) ·
[#3390](https://github.com/DenisSergeevitch/whales2human/pull/3390) ·
@ormeilu with OpenAI Codex. Same agent designed the comparison, reused
the parent selector and independently implemented the row scan.

## Run

Use Python 3.11+ from the repository root. Download the linked
[S19A CSV](../../SOURCES.md#s19a-retagged-deployment) as `retag.csv`
in external directory `D`. The table by Maor Assayag, Shane Gero, Orr
Paradise and Roee Diamant (2026) reannotates Dominica Sperm Whale Project
recordings. No separate dataset licence identified. Both programs check
the [pinned hashes](plan.md#reconstruct-the-comparison) of that CSV and
the local [T-1632 attachment intervals](../behaviour-labels/deployments.csv)
before scoring. No manual classification.

```sh
python3 -I experiments/type-at-length/audit.py "$D/retag.csv"
python3 -I experiments/type-at-length/check.py "$D/retag.csv"
```

The first command prints [results.txt](results.txt). M counts H matches,
P counts own repeats, H+ and P+ are exclusive wins and the dash counts
neither. E0 and E1 hold tag and P, then also H length. “fixed” adds X
length, plus Bout on the two rows marked + bout. “range” gives exact
attainable totals and “var” counts observations in boxes with a variable
total. H frequencies show selection by cue. Groups are listed by tag
suffix and dates as day-month-year. Use `--rows` on either program for a
local table of every guess and miss (P, H, X CSV row numbers counting the
header as 1, then H and P hit flags). Keep this table private.

The second program scans the original CSV separately and counts every
possible donor for each return. The three expectations are 51773/693,
1429/18 and 79. All 145 row triples and both hit flags agreed.
As a diagnostic after scoring it also checks all 370 possible pair swaps
within the 65 final boxes. Even the 41 swaps of distinct types preserve
the total. The proof for arbitrary permutations is that at least one
side is constant in every box. The first program uses exact bounds instead.
The five-click check gives 65 and 74 hits on 75. No changed rule or refit.

## Coverage and timing

The [plan](plan.md) lists the 14 development or spent dates. The
[register](../../tools/encounters.csv) identifies the overlapping views.
From 3,933 marks, 3,775 passed the role and tag filter. Of 1,401 adjacent
wearer pairs, 155 met the parent gap, intervening-call and type rules.
Attachment excluded four, duplicate wearer credits six. All 145 remaining
triples passed a prefix check with X and later starts removed. They span
18 tags, 12 dates and eight connected groups (no returns retained for
12 or 13 May 2016). The 390 distinct catalogue rows list 2,176 clicks.
A return can become the next history mark. This is a calculation check
on [#2709](../heard-type-audit/README.md), with no independent encounters.

The tag clock places the end of H at least half a second before X begins.
We take segmentation and local roles from the annotations. A prefix check
does not validate their availability online. No waveform or movement data
entered the comparison. Sampling precision, filtering, propagation,
competing arrivals, echo, masking and clipping are unresolved. Assignment
and attachment screens are retrospective, and the pooled role can include
several animals [even on sw061b](../../theories/current/second-voice.md).
The recorded gap does not establish silence or arrival order at a particular
listener. Holding tag, prior type and bout cannot control all shared activity.
