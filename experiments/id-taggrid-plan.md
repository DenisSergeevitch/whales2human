# Does fixed-grid counting transfer to the stereo tag clock?

Exploratory by @alitsvin with Codex. [#2262](https://github.com/alitsvin/whales2human/blob/deebaa1c5602bc1de45a2c342d16fceb20acda03/experiments/id-gapcount.md)
checked S04 and Remote, #2268 shifted those boundaries and #2271
checked repeated picks. [#2259](https://github.com/alitsvin/whales2human/blob/015597230a4250bd98e1a42d6a708325d16ae341/experiments/id-eighthtag.md)
used seven supplied marks in selected tag components. Here predict
visible worksheet counts on whole integer tag seconds independently
of those selections. The grid and counts may reflect truncation,
inferred clock placement, device or click density. No caller,
biological count, identity, listener or behavioral inference.

## Support before scoring

[Support freeze](id-taggrid-support-plan.md). March 2, 2015,
sw061b. Reuse #914 timing join of lines 2–219 in S19A grouped in
first-seen REC order then numeric Whale and line to S07 clips
1204–1422 except 1390. Origin is rounded (row start minus 0.5 s)
times 120000, rounding after multiplication. Round tag times from
TsTo and cumulative positive ICIs until nClicks or 40 increments
to native samples, ties to even. Use all 1,270 tag rows including
partial annotations, preserve close events and ties, remove whole
duplicate timing rows. Cluster at gaps >30 s from previous maximum
visible reach. Keep [s,s+1) plus real 20 ms both sides within one
crop. Choose lowest covering clip number for each whole tag second.

Of 155 distinct covered seconds, 30 are covered twice. One is empty,
15 exceed 12 entries. Keep all 139 containing 1–12 entries on both
channels including clipping. Five clusters and 130 selected clips.
Flag four eligible seconds intersecting a partial annotation's
declared duration and repeat excluding them. Show separate results
for the 71 seconds overlapping the first-to-last mark spans of the
earlier 71 selected sets and the remainder. These are dependent.

## No adjustment for the tag

At context end apply #2262 separately on each channel. SciPy
fourth-order 3–20 kHz Butterworth SOS forward/backward over the
second plus margins. Absolute local maxima via default find_peaks
inside the second. Greedy descending height, earlier ties, strict
>10 ms separation, first 13. Choose earliest maximum log height
ratio to next peak over ranks 1–12, zero if absent or nonpositive.
Compare with fixed #2262 mode one and median three. Check the
strongest predicted number of survivors, equal counts and sorted
timing matches within 240 samples inclusive for full recovery.

Primary channel one requires more exact counts and lower mean absolute
count error than both constants overall and after each cluster omission
retaining at least 50 seconds. Show full timing recovery, count-only,
overcounts, undercounts, clipping, short pools, each cluster and all
omissions. Secondary channel two is paired. Report predicted count
agreement and joint and discordant exact-count and full-timing results.
Check unique coverage and predictions independently. No inference
across days, independent devices or continuous unselected audio.

## Post-score export correction

After the [#2280 review](https://github.com/DenisSergeevitch/whales2human/pull/2280#pullrequestreview-6488580840), reconstruct click offsets and crop origins from hash-verified S19A locally. Neither within-second annotation positions nor exact crop starts belong in the exported tables. Preserve derived coverage, count and error fields and detector peaks measured from S07. Replay both channels, require all retained columns, counts, summaries and cluster omissions unchanged, then check independently from the pinned sources. This changes storage only.
