# Can a constant clock rate fit the San Ignacio calibration pings?

@SeiOkami with Codex · 30 December 2026 · New retrospective instrument audit.

Tenorio-Hallé, Thode, Swartz and Urbán R. used ambient sound to estimate
changes in clock lag between two autonomous recorders in each of two
arrays. Their initial linear correction used calibration information and
a shared transient. The added nonlinear correction came from ambient
cross-correlations and their check used separate transponder pings.
They report roughly 1 ms agreement on the pings after correction.
Can a freely chosen linear clock correction reach the same precision on
those pings, even with an arbitrary intercept and full access to their
published medians?

## Input and scope

Use Tenorio-Hallé's 2021 UC San Diego dissertation, eScholarship record
[7dx302j2](https://escholarship.org/uc/item/7dx302j2), document locator
[1f27aa64390c9b849c0b56068dbc06d9](https://escholarship.org/content/qt7dx302j2/qt7dx302j2_noSplash_1f27aa64390c9b849c0b56068dbc06d9.pdf).
Use Chapter 3 sections 3.3.2, 3.3.5 and 3.3.6, Fig. 3.7 (printed p. 57),
Fig. 3.8 (p. 58) and Table 3.2 (appendix 3.8.2). Credit the article's
[authors](https://doi.org/10.1121/10.0004996) and the 2018 Laguna San
Ignacio Ecosystem Science Program field team. The dissertation text and
publication's reported precision were visible before planning. No
contrast was calculated. The publisher returned no PDF bytes to the
initial download requests. The plan pins the repository's document
locator and printed sections. Record the PDF digest before reading
values if a fresh publisher download succeeds, or record the publisher
page-render version, size and pixel reading if that is the only
accessible copy. Stop if the table and plotted curves cannot be read
directly from the document. Machine summaries of the plot or table
are ineligible.

Use all Table 3.2 calibration batches from the RO and GB recorder pairs
during the single roughly ten-day February 2018 deployment. One batch
median represents its series of pings. Use days in the publication's
clock for comparisons and date omissions, and count this as one
deployment. Figure 3.8 provides a cross-check on the table's
row alignment, not another sample. No recordings or reservations are
needed. No known project fault applies to these new sources. Nearby
work on two tags in Norway used individual acoustic marks, differing
paths, and different deployments. The HARP clock test predicted
recorder transients in California. No overlap is identified with
those samples or the recent endpoint and seabed tests. [T-1514](../../theories/current/two-tags-one-lag.md)
· [#4613](https://github.com/DenisSergeevitch/whales2human/pull/4613)
· [#4634](https://github.com/DenisSergeevitch/whales2human/pull/4634)
· [#2101](https://github.com/DenisSergeevitch/whales2human/pull/2101).

The emitter is a fixed transponder and the receivers are one pair of
hydrophones per array. Evaluate each pair separately. The calibration
compares field timing over days and makes no animal or listener
forecast. A result could motivate independently recorded timing
checks for T-1514 but cannot transfer a value, rule out tag movement
or change the translation progress bar.

## Reading uncertainty

Transcribe the array, printed datetime, signed median delay and IQR
from Table 3.2. Verify ordering, signs and median placement against
Fig. 3.8 with its displayed resolution. Treat repeated batches as
distinct within the same date. Repeated pings are not independent
replicates. Keep a private exclusions ledger if a row is ambiguous.

Read Fig. 3.7 by rendering the publisher page privately at 300 dpi
or using the publisher's page render if local PDF bytes are
unavailable. Require at least 12 pixels between adjacent labeled
major ticks in each direction and unobscured axes. Calibrate
linearly with the first and last labeled tick centers. On each axis,
allow independently moving either reference tick center by up to
2 pixels. Use intermediate labeled tick centers as a check, requiring
agreement with the resulting axis calibration within an additional
2 pixels. Use the full horizontal span consistent with the exact
table datetime and those choices, expanded by another 2 pixels.
At that span take the min and max vertical pixel positions of the
array's colored stroke, including its visible width, and expand
both by 2 pixels. Convert the resulting rectangle over all legal
vertical axis mappings. Expand its delay interval to at least
1 ms either side of its midpoint. Use no point estimates from
summaries, interpolation across missing color, or extrapolation
beyond the trace. A dashed guide or neighboring sample is not a
substitute for a table time. If the matching guide and the printed
time disagree beyond the measured reading allowance, or the curve
is absent or ambiguous anywhere in the required span, mark the row
unresolved. Do not assign conflicting dates based on appearance.
Render at a second resolution if possible or use a separate tick
calibration on the publisher render. An independent reading outside
the first interval enlarges the reported bound to include both
readings. If the classification then changes, report it as
unresolved.

## Comparison

Let r[i] be the Table 3.2 median after the full correction and let
q[i] be the Fig. 3.7 interval for the nonlinear lag removed. Use the
same lag direction for both. Reconstruct the residual after the
first-order correction as r[i] + q[i] after validating direction
from Eqs. 3.3–3.7 and the figure and table conventions. If the
table uses the opposite orientation, reverse q[i] for all rows in
that array. If alignment of the two signed conventions cannot be
confirmed, report both consistent global signs and require the
same verdict for both before drawing a directional-independent
conclusion. Repeat with table medians expanded by half their final
printed unit. The IQR describes within-batch dispersion, not a
confidence interval. As a sensitivity check only, expand medians by
the reported full IQR on each side as well. Use the median values
as printed for the nominal comparison.

For the same eligible rows, calculate these values in ms.

- Ambient correction. Use r[i] and the constant that minimizes the
  largest absolute departure. The maximum error at that constant
  is half the observed range. For interval sensitivity, report the
  largest possible error after fitting the best constant to any
  permitted values.
- Affine rival. Use the reconstructed pre-nonlinear intervals and give
  the rival a free intercept and signed slope in elapsed days.
  Report the smallest possible maximum absolute error over all
  affine lines and any delay inside each interval. This is the rival's
  most favorable fit. Report the midpoint minimum as a diagnostic.
- Check the affine lower bound with pairwise slope inequalities
  for interval feasibility at fixed error. Independently verify by
  evaluating the intersections of the lower and upper slope
  envelopes or by a separate linear program. Use a difference of
  0.001 ms as the agreement tolerance. Require at least three
  eligible distinct dates per array for the main claim.

The prediction is that the ambient correction fits within 1 ms of
some constant on at least one pair whose best affine error remains
strictly above 1 ms after the reading uncertainty and printed
precision sensitivity. If either metric straddles 1 ms, call that
array unresolved. A plausible affine fit at the target leaves the
case for a nonlinear correction unestablished by these checks.
Record per-pair counts, tolerances, all omissions, the full-IQR
sensitivity, each one-date omission with at least three remaining
dates, and the effect of allowing an extra 0.1 ms of path variation
per batch based on the study's propagation estimate. Report if
deleting one date removes eligibility. No population inference or
extrapolation between batches. A changing transponder path remains
a confound beyond the allowances tested. The comparison reuses the
study's fitted ambient curve and ping summaries. It evaluates the
shape of the correction at those calibration times.

## Replay

Keep manual input outside git at
`../private/san-ignacio-picks.tsv`, UTF-8, with header
`array datetime median_ms iqr_ms q_lo_ms q_hi_ms rounding_ms`
(tab-separated). Use `YYYY-MM-DDTHH:MM:SS` in the printed local clock.
Use blank q bounds for unresolved batches and document each reason
and each axis reading in a private log. Record the source locator,
document version and two extraction checks. The planned replay is

```sh
python -I -B experiments/recheck-san-ignacio-clock/check.py ../private/san-ignacio-picks.tsv
```

Register the source in SOURCES.md with the dated use row, source ID,
credits, exact printed subset, version and access limitations.
Distribute original analysis, locators and aggregate bounds.
The underlying rows, page renders and unlicensed figures stay
outside the repository.
