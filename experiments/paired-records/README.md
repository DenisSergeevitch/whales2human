# Reproduce the deployment audit

Follow [T-39](../../theories/current/paired-records.md) and its
[conditional plan](plan.md). No scoring of movement, external programs
from the study teams, R workspaces or private IDs. The audit.py and coverage.py readers
check every source hash. Run audit.py before the independent check. Files belong outside the checkout. Python 3.12.16,
SQLite 3.38+ and Poppler pdftotext 25.03.0 on Linux were used.

## Date and identifier audit

From the repository root with curl, pdftotext and Python on PATH:

```sh
D="$(mktemp -d)"
F=experiments/paired-records
for id in 964726 968456; do
  curl -fsSL "https://doi.pangaea.de/10.1594/PANGAEA.${id}?format=textfile" -o "$D/$id.tab"
done
curl -fsSL https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.914397/pdf -o "$D/field.pdf"
curl -fsSL https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/guerra_etal_2017.pdf -o "$D/guerra.pdf"
python3 -I "$F/audit.py" "$D"
python3 -I "$F/check.py" "$D"
```

Expect six candidate matches from 132 combinations and a 363 min
nominal attachment overlap. See [all six dates](../../theories/current/paired-records.md).
The SQL check uses the rounded row locations independently of the event
headers. It checks a separate manual reading of both starts. Of 56 equal
numbers, expect 12 segment means above the published maximum, four by
more than 100 m. The May check enumerates every ordered five-dive subset
of the nine eligible deployments. Its best and next-best mean absolute
errors should be 3.903 and 42.866 m, agreeing with the dynamic program.
The 60, 180 and 300 s summaries reuse the underlying observations.
Use the pinned bytes. When a provider changes formatting, inspect the
release and extraction before making a new comparison.

## Optional check of the tag inventory, gaps and field files

Use the [Marques supplement, lines 65–69](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
to obtain the original clall.txt (417,146,705 bytes, file download,
not an HTML preview). Place it at `$D/clall.txt`. Do not run the notebook.
Check the [terms and credits](../../SOURCES.md#s-pair-records-deployment-inventories).
In the same shell:

```sh
curl -fsSL https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377/ListOfTagsUsed.txt -o "$D/tags.txt"
for key in 956fs m2s4z; do
  curl -fsSL "https://osf.io/download/$key/?version=1" -o "$D/$key.csv"
done
python3 -I "$F/coverage.py" "$D"
```

Expect 30,064 and 22,397 distinct marked times on the two New Zealand
tags, with 184 and 136 internal gaps over five seconds. One of eight
2021–22 candidate Azores IDs is in the click file. These are availability
counts. They neither identify social codas nor establish silence.

For a second count, scan time stamps in file order with this separate
check. It aborts if a tag stream is out of order.

```sh
LC_ALL=C awk '$3 ~ /^"pm13_061[ab]"$/ {
  k=$3
  if (n[k] && $2+0 <= last[k]) exit 1
  if (n[k] && $2-last[k]>5) gaps[k]++
  n[k]++
  last[k]=$2+0
} END {for (k in n) print k,n[k],gaps[k]}' "$D/clall.txt"
```

No event-level causal check can run from these fields. The two endpoint
spans in coverage.py assume the printed tag starts are the recording
origins. They are a sensitivity calculation only. A one-second shift
does not add missing sensor channels.
