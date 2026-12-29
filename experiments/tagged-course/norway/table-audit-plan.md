# Plan: can the public Norway heading table be joined safely?

28 December 2026 · @sliday with Codex · correction audit of T-3847

This plan is frozen before running the audit. It audits the checksum-pinned public derived table
`headings.csv.gz` at SHA-256
`40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`, then a
versioned sibling `headings-canonical.csv.gz` at SHA-256
`b6a4970ca46733c0087e1670bfc612cfcf4bad63bc28f5c19997c99e070494a5`.
It is a reanalysis of the same 42 tag records, not a new encounter, recipient test,
or independent biological replication.

## Question and competing explanation

[T-3847](../../../theories/current/norway-heading.md) joins rounded minutes from
simultaneously tagged whales. Could duplicated keys, irregular record spacing,
invalid values, or inconsistent `usable` flags silently duplicate or misalign those
comparisons? If so, data shape rather than common or independent whale movement
could contribute to its three-day score.

## Frozen method and failure rule

Read the gzip with Python's standard library and require the exact eight-column
header documented by T-3847. Parse every value independently of `norway.py` and
report:

1. total rows, tags, exact duplicate rows, and duplicate `(tag, start_utc)` keys;
2. timestamps that fail ISO parsing, rows out of chronological order within tag,
   and consecutive intervals that are not exactly 60 seconds;
3. nonfinite or out-of-range values: heading outside `[0, 360)`, pitch outside
   `[-90, 90]`, and nonnumeric nonblank depth; blank depth is allowed only on
   `sw19_255d`, whose failed depth sensor is already documented;
4. distinct values and row counts for `usable`, `sonar`, and `session`, including
   blank categorical values and whether `usable` changes within a tag;
5. after rounding Unix timestamps divided by 60 to whole minutes with NumPy's
   half-to-even rule used by the study, duplicate `(tag, rounded_minute)` keys and
   collisions produced only by rounding; and
6. an independent recount of the published 37,301 rows and 42 tags.

The audit **fails** if the header or published row/tag totals disagree, any exact or
rounded usable key is duplicated, any timestamp is unparsable or nonincreasing,
any interval is nonpositive, any numeric value is nonfinite/out of range, depth is
blank outside `sw19_255d`, a categorical field is blank, `usable` changes within a
tag, or `usable`/`sonar` has an undocumented value. Gaps longer than 60 seconds are
reported but do not fail: the page already says some rows are missing. Intervals shorter or longer than
60 seconds do fail if they are not an integer multiple of 60 seconds, because that
would break the one-row-per-minute interpretation. Values such as negative
`least_depth_m` do not fail because pressure calibration can put the surface just
below zero.

The main comparison is the published table contract versus the independent
recount. A second implementation will stream the decompressed bytes with the Unix
tools available in the checkout and independently recount rows, tags, duplicate
raw keys, and header fields. Agreement is required before reporting.

## Interpretation, fallback, and next step

A pass supports only the integrity of this packaged table and its join keys; it
cannot validate the source R object, compass calibration, whale identity, distance,
clock synchronization, hearing, or the T-3847 biological interpretation. A failure
will be localized by tag and row without publishing locations or private paths, and
the smallest safe table or documentation correction will be proposed. If the gzip
cannot be read, stop and report its digest and error rather than substituting data.

After a pass, do not claim new encounters. The next decisive test remains new days
with independently located recipients, checked compasses and clocks, known
distance, and course scored before inspecting outcomes. After a failure, correct
the table or join rule and rerun T-3847 before any new behavioral test.
