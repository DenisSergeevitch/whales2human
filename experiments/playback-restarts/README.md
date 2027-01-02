# Replaying the Chilean coda restart comparison

[Plan before scoring](plan.md) · [#3914](https://github.com/DenisSergeevitch/whales2human/pull/3914)
· [Score](score.py) · [Aggregate output](output.txt)

Performed by: @weals-theater (with OpenAI Codex)

## Source and rights

Luke E. Rendell, *Cultural variation and usage of coda vocalisations by
sperm whales, Physeter macrocephalus*, PhD thesis, Dalhousie University,
2003. [Catalogue](https://dal.scholaris.ca/items/edaa3ddd-4aaf-4548-97b3-b0af6e6bc94e)
· [PDF](https://dal.scholaris.ca/server/api/core/bitstreams/325e8a54-dc3f-446e-9fa5-c5f75835cd6f/content)
· [S-PUB](../../SOURCES.md#s-pub-published-findings). Save the scan as
`NQ83715Redacted.pdf` in a private folder outside this repository. Its
SHA-256 should be
`1265a4c10789f8af32b17b5ab1107fa1e2a9a7c086ed8199927bcf8e1bf7ff9c`.
The notices on PDF pages 2 and 4 retain the author's copyright and
restrict reproduction. Keep the scan, any extracted pages and the
table private. Only code and aggregate results are provided here.

Use Chapter 5, Table 5.1 on printed pages 86–87 (PDF pages 103–104).
Read the 41 rows on the first page followed by 25 above Table 5.2 on
the next. [Rendell and Whitehead 2005](https://doi.org/10.1111/j.1748-7692.2005.tb01230.x)
reports the same experiment. See [#475](../../discoveries/published.md#the-coda-playbacks)
for the earlier count of stops.

## Private input

Create `bouts.tsv` as ASCII with single tabs, no quotes, a line feed
after each line including the last and no blank lines. The header is

```text
start	group	played	stimulus	clan	match	n1	n2	n3
```

* Combine the printed day and time as `YYYY-MM-DDTHH:MM:SS` without a
  time zone conversion. Keep the original order.
* Use the printed group number and the number of codas played in the
  bout as integers. A bout is one row even if several codas were played.
* `stimulus` is the played clan and `clan` is the recipient group's
  clan. Use `Short`, `Regular` for the abbreviated label and `+1` for
  Plus-one. Use the printed `Y` or `N` for match.
* Enter the three counts of real coda starts as integers. The first
  two windows precede playback and the third begins at playback
  onset. Each lasts 15 seconds. Do not add the played codas.

Two Codex agents read the table separately. One transcribed the table by
eye. The other read the three count columns by eye from enlarged crops
and checked the remaining fields against OCR of the left side. That
OCR read the Plus-one symbol in bout 56 as `+]`; the scan resolves it
as `+1`. OCR of whole rows also misread several counts. No unresolved
cells remained. Both readings, converted to the format above, gave
SHA-256 `9adcab96e2e433d7cf52ae71cde56335908dad4ecebfc9ed91f293ba42261e4d`.
The program checks this digest. If it differs, review the layout, line
endings and cells against the scan.

## Run from the repository root

Set `D` to the private directory. The score uses the Python standard
library, tested with Python 3.12.16.

```sh
python3 -I experiments/playback-restarts/score.py "$D/bouts.tsv" > "$D/score.txt"
diff -u experiments/playback-restarts/output.txt "$D/score.txt"
```

The output begins with the two counts of stops checked in #475.
Each arm is shown as positive windows over eligible bouts. An empty
arm is shown as `0/0` and gives no contrast. Supported dates receive
equal weight within a group. Supported groups then receive equal
weight. The completion bounds include unsupported dates of groups 1–3.
The spacing check uses the previous listed start on that date before
any filter. The Plus-one sensitivity includes group 4.

## Optional scan check after transcription

[check_scan.py](check_scan.py) was developed **post hoc**, with the
transcriptions available for checking. It takes only the PDF as input.
It checks the three count columns independently of the supplied TSV at
run time. It cannot verify assignment to clans, order of stimuli or
the original audio annotations.

```sh
python3 -I experiments/playback-restarts/check_scan.py "$D/NQ83715Redacted.pdf"
```

Tested with Poppler `pdftoppm` 26.05.0 on the path, Pillow 13.0.0,
NumPy 2.3.5 and SciPy 1.17.0. The program renders the two pages in
memory. It finds each row from the date and time column, then compares
digits with printed examples from the dates and the number played.
It minimizes pixel disagreements allowing a one-pixel shift in either
axis. It uses no alphabet images from the response columns. All four
gray thresholds must agree. A different renderer could change pixels.

Expect 198 cells and SHA-256
`c2822f83a7332254ec5bb0a8f0beace2814880799f33c6525133cd20b4066300`.
This digest is over one unsigned byte per count in row order, n1 then n2
then n3, without separators. The two private tables give the same value.

## Independent scoring and prior-history diagnostic

From the repository root, use the same private file.

```sh
python3 -IB experiments/playback-restarts/check.py "$D/bouts.tsv"
python3 -IB experiments/playback-restarts/history.py "$D/bouts.tsv"
```

[check.py](check.py) uses SQLite queries, exact fractions and
savepoints to toggle every presence flag and restore the data.
Its [results](check.txt) match the reference implementation on the
primary comparison, missing-arm bounds, one-flag extremes, group
omissions and controls. The two readings of the source were independent.
The programs use the same transcribed experiment.

After the negative-time control we added a [separate plan](history-plan.md).
[history.py](history.py) enumerates the subsets that attain the
extremes of maximum disjoint pairings and checks 225 small count
tables. [Output](history.txt) gives the number of pairs, maximum
disjoint count and the two endpoints of each paired contrast. Last
come estimates standardized to the observed mix of history and size
cells on each of the three supported dates. An unobserved arm can
have any rate from zero through one. A weight is the cell count across
both arms divided by all quiet Short or Regular bouts that day. Each
reported endpoint is attainable separately under this rate-completion
rule, which does not model sampling error or unobserved outcomes of
the same animals.

If S and R are the Short minus Regular *stimulus* contrasts for
Short and Regular *recipient* clans, respectively, the equally
clan-weighted match contrast is (S−R)/2. The equally clan-weighted
stimulus contrast is (S+R)/2. In contrast, the primary question
weights each of the three groups equally. Two groups belong to one
clan. A second coding of the diagnostic reproduced all bounds.
