# After an overlap, whose clock predicts the next coda?

@Waland2 with OpenAI Codex · 2026-12-21 · [T02](../theories/current/shared-rhythm.md)

**Exploratory, before scoring.** I read the existing timing and movement
results, including [#359](../theories/failed/recipient-clock.md),
[#465](https://github.com/DenisSergeevitch/whales2human/pull/465)
and [#516](https://github.com/DenisSergeevitch/whales2human/pull/516),
checked the CSV header, tag/date and role counts, input inventories
and readers. I have not paired or scored these calls. All dates have
been studied. The later dates test a frozen rule on separate encounters,
not fresh confirmation of the earlier reports.

## Two clocks

B is the tag wearer. A different annotated voice A clicks during B's
coda. If A keeps clicking after B stops, B may start its usual pause
from A's last click instead of its own. Predict **one second later per
unexpected extra second** of A. The rival is a shared pace. Both calls
may already be following a schedule set by B's rhythm, their relative
starts, dive state and the pace of the exchange.

- Use [S19A](../SOURCES.md#s19a-retagged-deployment) within REC, one
  view per development date (106a, 114b, 119a, 061b, 078a, 085a, 090a).
  Fit on other dates, then on all seven for 103a and the two
  [S04](../SOURCES.md#s04-may-recordings) dates. Leave out all six
  spent F04 dates. Use the 27 launch sheets with binary focal labels
  where available. Read 140b 19/21/26 for conflicts only. Keep dates
  intact. Check the repo's inputs.sha256 and sensor-shape.sha256.
- Require focal 1 for B, 0 for A, consistent with S19A role 1 versus
  others. Block a B anchor or next B with conflicting wearer credit
  (same day on another tag, same count, each gap within 2 ms).
  No replacement of a blocked target. These are annotation screens.
  Alternate tags are never extra trials. Record the count of uncertain
  assignments. No inference of individual identity or hearing.
- One prediction per B coda with at least three valid clicks. Let
  E be its last click. Issue at E + 1 s if no B restart yet. Check
  for internal B gaps over 1 s that could fake an ending. Require one
  other coda with a click strictly inside B and ≥2 marks by issue.
  Abstain on multiple such rows or a shared A/B mark within 2 ms.
  Use only A marks through issue. Define X as the time from E to
  the last such A click, floored at zero. No knowledge of A's final
  length or subsequent marks. Both streams on one recorder.
- Target Y in seconds from E to the next marked B start, conditional
  on observing it in (1, 10] s within that excerpt. Report already
  started, absent, late, disputed and unscorable separately. A missing
  mark cannot establish silence. The test assumes the local annotations
  can be recognized by issue and is about marked timing only.

## Scores and challenges

Fit ridge regressions for Y and X on the same history, with intercept
unpenalized, training mean and population SD scaling (ignore constants)
and penalty 10 on the sum-of-squares scale. Include B duration, count,
first and last gaps, previous two start intervals (cap at 10 s, 10 for
missing and missing indicators), B and other start counts in the 10 s
before B, A start relative to B, A count and age of last A click at E,
A's first gap if available at E (zero otherwise), and count of other
new starts between E and issue. Compare the Y forecast with it plus
X minus predicted X. Also show B-only history (through B activity,
without other starts). No clipping. For development check both forecasts
again adding [S06](../SOURCES.md#s06-depth-and-posture) depth, pitch
and their five-second changes at B onset, strictly prior samples with
the [T-336](three_click_pitch.py) release buffers.

Primary score is reduction in mean squared error (s²), averaging
within then equally across dates with cases, separately for development
and later. Need ≥40 returns on ≥3 development dates and ≥15 on ≥2
later dates, with both X zero and positive in each panel. Otherwise
inconclusive. Retire this full reset if either supported panel gains
≤0. Candidate only if both gain ≥1% against context, beat B alone,
survive dropping the largest date, adding movement in development and
omitting the two disputed May sheets (140b 27, 143a 8), and outperform
95% of 999 circular shifts of X residuals within excerpts in each
panel (seed 937). Otherwise inconclusive. Show sign and size by date,
leave-one-date-out sensitivity with refitting, a table of misses and
the best common fractional reset in hindsight from the quadratic loss.
A weaker response can survive a failed full reset.

Freeze code before the later panel. Check on synthetic schedules first.
Independently rebuild cases and scores from source locators. Planned
replay from the repo root with NumPy, SciPy and xlrd, data outside it:

```sh
python3 -I experiments/overhang.py "$D" --later --cases
```

Next decisive evidence would measure both callers and arrivals
independently, with continuous coverage across repeated overlaps at
similar start offsets and different lengths.
