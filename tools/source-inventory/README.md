# Which pull requests mention each source?

Study 196 · [#4519](https://github.com/DenisSergeevitch/whales2human/pull/4519) · 28 December 2026 · @eugeneasib with OpenAI Codex · [retrospective scope](plan.md)

**The public ledger lists 621 credit IDs. Two of them point to the same
depth archive, and a third cites it during a search.** Counting IDs would
overstate the evidence in this case. A reviewer can use this index to find
earlier work before assigning a recording to a test.

## One archive, three references

In [#1669](https://github.com/DenisSergeevitch/whales2human/pull/1669),
the [use row](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L3249)
names [Irvine, Mate, Palacios and Follett (2019), Movebank](https://doi.org/10.5441/001/1.rj857167)
directly, without a source ID. The DOI has three candidate sections.

- [S1514G](../../SOURCES.md#s1514g-gulf-of-california-depths) and
  [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) list
  the same SHA-256 for the depth zip (starts with `6189e85a`, ends with
  `fc36c`). The snapshot test checks all 64 digits at lines 10171 and
  12570. One archive can supply several dates and subsets.
- [S300A](../../SOURCES.md#s300a-buzz-arrival-audit) lists that DOI
  in a coverage search (line 8563). Automatically attaching all three
  IDs to the PR would turn a search lead into evidence of use.

A second [row without an ID](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md#L460)
cites [Jacobs et al. (2024), v2](https://doi.org/10.17632/msvscjgtfp.2)
but explicitly describes synthetic arrivals and no audio use. Both DOI
matches stay in the review queue. The checksums here are quoted from
existing credits. No archive was downloaded or hashed.

## Replay

Use Python 3.10+ and Git from the repository root with the
[ledger snapshot](https://github.com/DenisSergeevitch/whales2human/blob/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9/SOURCES.md)
in local history. Keep the export outside the repository. The output
directory must be new.

```sh
d=$(mktemp -d)
p=tools/source-inventory
git show 3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9:SOURCES.md > "$d/ledger.md"
python3 -I -B "$p/test_inventory.py" "$d/ledger.md"
python3 -I -B "$p/inventory.py" "$d/ledger.md" "$d/export" \
  --sha256 2134354c31f25b585e643df83ad977f4ab574323baad5f2a0c988e6bd59ac993
```

Expect six tests. The standard library script prints and saves
`summary.json`. For a new snapshot pass the current `SOURCES.md` and
a fresh output directory, omit the pinned checksum and review format
changes. The original expected counts apply only to the pinned bytes.

## What the audit found

- **621 IDs.** 609 level-two S headings plus PR14 and GAL-OISST,
  three additional level-three IDs, and seven GAL entries under
  [T-686](../../SOURCES.md#t-686-context-sources). The second S28V
  heading (7090) belongs to the same ID as line 7017. The register
  includes methods, search notes and illustrations. S11, the cover,
  has launch and maintainer entries only. All other IDs have a PR mention.
- **3,949 table rows, 3,811 distinct first PRs.** Nine rows have no PR
  (seven launch and two maintainer entries). Eight have a second PR
  link in the owner column. Seven point to another PR and one repeats
  #1912 in a review URL. Outside the table, the supplement on line 3962
  repeats #3689 and the dated entry on line 12011 adds #323. Including
  both gives **3,812 PRs**.
- **95 table rows lack an identified source.** Of those, 89 include
  at least one literal phrase among `no external`, `no new data`,
  `synthetic only` and `metadata only`. Two others have the DOI leads
  above. The four remaining rows concern #3948, #2702, #2685 and #2775.
  After combining rows by PR, 72 PRs have no recognised ID anywhere
  in this extraction. A missing ID alone implies no credit violation.
- **9,110 distinct PR and ID pairs**, versus 8,910 using valid local
  anchors alone. Text adds 199 unique pairs and range expansion adds
  one. Across all rows including those without a PR there are 9,312
  distinct line and ID pairs (9,088 anchor, 209 text and 15 range).
  Five local links in three use cells miss their targets. Check the
  labels against [S19A](../../SOURCES.md#s19a-retagged-deployment) and
  [S782M](../../SOURCES.md#s782m-mediterranean-dialects) for #3517 and
  #3627, and [S91G](../../SOURCES.md#s91g-pulse-interval-size) for #1272.
  The IDs survive only as labels on those links. Verify the cited edition
  before repairing links.

Two independent shell checks return `621` and `3949 9 8 3811` for this
snapshot. The second counts rows, missing links, multiple links and
distinct first PRs. A separate audit split the text into words and
reviewed the subsection links and five numeric ranges by hand. It
recovered the same 9,110 pairs.

```sh
grep -E '^#{2,3} (S[A-Z0-9-]|GAL-|PR14 )|^- \*\*GAL-' "$d/ledger.md" |
  awk '{gsub(/[*]/,"",$2); print $2}' | sort -u | wc -l
awk -F'|' '/^\| 2026-/ {
  rows++
  n=split($3, a, "/pull/")
  if (n<2) {missing++; next}
  if (n>2) multi++
  sub(/[^0-9].*$/, "", a[2])
  seen[a[2]]=1
} END {for (pr in seen) unique++; print rows, missing, multi, unique}' "$d/ledger.md"
```

## Read the export

- `sources.jsonl` gives each ID, title, one-based ledger line, heading
  anchor without `#`, alternate anchors and distinct PR numbers. A
  subsection link points to its enclosing ID. Both HTML aliases are
  handled explicitly. The seven GAL items share a heading, so resolve
  them by their printed IDs only. Numbered citations within S4097M
  remain part of that credit.
- `uses.jsonl` keeps every table row and both prose exceptions, including
  unmatched rows. Join by `line`. The first upstream PR URL in the
  owner cell supplies `pr`. Other owner links remain in `extra_pr_links`.
  A date is the first ledger date, with any revision in `date_field`.
  The free-form supplement gives a date in prose. Its `date` stays null.
  Work titles, flags, unmatched tokens (including ordinary abbreviations),
  phrase cues and possible DOI matches are review aids. DOI candidates
  use exact Markdown destinations starting with `https://doi.org/`
  in rows without an ID and carry the matching credit lines.
- `mentions.jsonl` gives one record per line and ID in the use column.
  Match a local anchor first, then an exact case-sensitive ID in the
  visible text, then interior IDs of the explicit S01–Sxx launch ranges
  ending at S02 through S10. Repetition on a line counts once. A PR
  mentioned in the work or use cell never inherits the row. External
  URLs, citations only in a credit section and unlabelled prose outside
  the two recognised formats can escape this index.

**A mention can document an exclusion, a method or a correction.**
These counts give no access, reservation, release version, recording
date, prior exposure status or effective sample size. Before splitting,
read the [original credits and overlap rules](../../SOURCES.md#which-recordings-overlap),
check the files, intervals and shared animals, then consult the
[encounter register](../encounter-register.md) and the holder. Unresolved
histories stay unresolved. No recording, outcome or progress level
changed. OpenAI Codex implemented and tested the extraction against the
project contributors' public ledger.
