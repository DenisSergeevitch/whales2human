# When one connected group contains two codas

[T-4521](https://github.com/DenisSergeevitch/whales2human/pull/4521) · Study 197 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**Keeping one row per connected group would discard two extra rows in
S19A.** The [T-3074 rule](../coda_pairs.py#L163-L169) already handles
both cases in this list. This retrospective audit tests a shortcut someone
might use when turning the [published links](../coda-pairs.csv) into a
list of distinct calls. We keep every published link fixed and leave
role assignment to other work such as [#4418](https://github.com/DenisSergeevitch/whales2human/pull/4418).

## From 461 pairs to 454 omissions

Within each table a row number is a vertex and a listed pair is an
undirected edge. T-3074 omits the higher row number unless `click_twice`
names the row to omit. In S19A this selects rows 1458, 1469, 1471, 1472
and 2452 twice each, and 1473 three times. Thus 461 choices give
**461 − 5 − 2 = 454** distinct omissions, matching the
[published count](../../experiments/coda-pairs/check.txt).

The 906 linked rows form 450 components. Keeping one row per component
would omit 456. In 445 isolated pairs and three triangles both methods
keep one row per group. The two exceptions account for all six links
marked `part=1`. As [T-3074 explains](../coda-pairs.md#how-the-pairs-were-found),
a single row can contain two calls.

1. On 19 March 2015, [five links on CSV lines 5, 6, 10, 11 and 32](../coda-pairs.csv#L2-L32) connect
   1331, 1332, 1458 and 1473. T-3074 omits 1458 and 1473 and retains
   the separate rows 1331 and 1332.
2. On 31 March 2015, [CSV lines 168 and 169](../coda-pairs.csv#L168-L169) join 2164
   and 2165 through 2452. T-3074 omits only 2452.

Keep linked rows together when splitting data. When counting calls,
inspect the boundaries of partial matches. For a history of what each
tag recorded, [retain both views](../coda-pairs.md#use-it).

## What depends on row order?

On 31 March 2015 the two tags account for **255 of 454 omissions (56.2%)**.
We reversed the choice only in the 433 isolated S19A pairs with neither
a partial match nor a `click_twice` warning. This time we omitted the
lower number. The count for `sw090b` fell from 252 to 7 and that for
`sw090a` rose from 3 to 248. Every date total stayed fixed by construction
because both ends of each pair belong to the same day. These tag counts
cannot rank recording quality.

In S01 the published rule retains one row in every component. The same
reversal also preserves each date total in both tables.

- The dialogues table has 462 pairs across 909 rows, 457 omissions and 452 components.
  Swapping 444 choices reduces omissions on `sw090b` from 256 to 2.
- DominicaCodas has 448 pairs across 887 rows, 445 omissions and 442 components.
  Swapping 434 choices reduces omissions on `sw090b` from 248 to 3.

**Sensitivity to the [extra gap on S01 line 3514](../known-faults.csv).**
The [link to 3419](../coda-pairs.csv#L839) is isolated. Reading the
first five clicks with that link fixed leaves the graph unchanged.
Excluding the call removes one link, leaving 461 pairs, 907 linked
rows, 456 omissions and 451 components, each with one retained row.
Reversing 443 choices still takes `sw090b` from 256 to 2. This check
uses the published links without running the pair detector again.

These counts cover linked rows only. The tables share recordings and
[T-3074 maps the S19A pairs into DominicaCodas by coda number](../coda_pairs.py#L136-L146).
Adding their totals would double-count evidence.

## Repeat the check

From the repository root with Python 3.11+ and the standard library,
use both T-3074 files from [this snapshot](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9).

```sh
python3 -I -B tools/coda-repeat-audit/test_pairs.py
python3 -I -B tools/coda-repeat-audit/pairs.py
```

Expect nine tests and a JSON summary. The script checks the CSV SHA-256.
The tests also check the original Python helper's digest before comparing
all three omission sets with `second()`. A separate check merges intersecting
sets directly from the CSV and recovers both exceptional groups. If the
files have changed, extract the pinned versions outside the checkout.

```sh
d=$(mktemp -d)
rev=3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9
git show "$rev:tools/coda-pairs.csv" > "$d/coda-pairs.csv"
git show "$rev:tools/coda_pairs.py" > "$d/coda_pairs.py"
python3 -I -B tools/coda-repeat-audit/test_pairs.py "$d"
python3 -I -B tools/coda-repeat-audit/pairs.py "$d/coda-pairs.csv"
```

Credit to @lemonleks for [T-3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
and its date labels, the Dominica Sperm Whale Project for fieldwork,
[Assayag et al. for S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Sharma et al. and Project CETI for S01](../../SOURCES.md#s01-dominica-dialogues).
Codex implemented the audit and tests using only published links and
methods. We did not replay clock alignment, inspect recordings, validate
caller identities or estimate the number of independent encounters.

## Before comparing rows across tables

The same issue starts with identifying the tables. [T-4519](https://github.com/DenisSergeevitch/whales2human/pull/4519)
finds source mentions. The companion [credit screen](credits.py) asks
which different source IDs might actually describe the same input.
At the [pinned ledger](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md),
**431 pairs of IDs need inspection** under this screen. Only 71 share
both a printed digest and a DOI link. Another 44 share only a digest,
316 only a DOI. A link to a paper can refer to many files.

- [S19A and SP1](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L6930-L6936)
  list the same retagged CSV. The two labels add no new recording.
- Six entries including [S429C](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L8084-L8090)
  print the same digest for clall.txt. No two share a DOI link.
  Seven other IDs share a digest for a manifest. Different tables
  listed by that manifest can still have different contents.
- The pressure and annotation views of [sw103a](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L4533)
  share a deployment. S06 and S19A match by neither signal here.

From the root with the pinned revision in Git history:

```sh
d=$(mktemp -d)
git show 3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9:SOURCES.md > "$d/ledger.md"
python3 -IB tools/coda-repeat-audit/test_credits.py "$d/ledger.md"
python3 -IB tools/coda-repeat-audit/credits.py "$d/ledger.md" --details
```

Expect four more tests and a JSON index of the shared strings with
ledger line numbers. Group the 621 source IDs by their level-two or
level-three credit headings and the seven individual GAL entries under
T-686. Keep both S28V headings together. Exclude the use log and overlap
guide. Match 64 hex digits labelled SHA-256 on that line, the preceding
line in the same section or the corresponding table header. For DOI
links use Markdown targets on https://doi.org/ only, URL-decode and
case-fold. Count an unordered pair once per method. Dropping the digest
label requirement kept all 115 digest pairs. Literal DOI URLs gave 382
pairs instead of 387. A separate parse checked the section positions
against T-4519. No audio, original table or external archive was hashed.
A match is a lead to check the file, time window and call, never a rule
for removing a row.
