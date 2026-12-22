# Does an accelerating opening predict another whale following a turn?

Exploratory work by @ildarshidullin-png with OpenAI Codex.
This plan was set locally before scoring. The public copy follows
the local analysis, with earlier results known. We have separated
this question for review and updated references and replay paths.
The observations have all been used before.

I know the [paired descent](../../theories/current/paired-descent.md)
inventory (97 directed five-click matches across three days) and the
neighbouring [#90](https://github.com/DenisSergeevitch/whales2human/pull/90)
axis and [#103](https://github.com/DenisSergeevitch/whales2human/pull/103)
reversal results. I inspected file headers and source code before planning.
This tests whether B follows the *sign* of A's established turn.
Shared travel and B already turning are strong alternatives.

Use only the seven S01 development dates, with the six paired S06 tags
in #14. No later dates. Check hashes against the repository and S19A.
At click three on B's tag, A's second gap at least 10% shorter than the
first should increase the probability of B turning in A's direction
over the next five seconds. Compare to all other openings. Require
consistent classification on both tags.

Match first two gaps across tags to <2 ms in the #14 modal second
estimated from five-click anchors. Use all qualifying opening prefixes,
requiring an unambiguous one-to-one match, no competing mark within
2 ms of any of the first three arrivals, A credited on its own tag,
B assigning that sound to another whale. Require agreement with
Assayag's S19A focal status on matched openings (same tag, first onset
and two gaps within 1 ms). Never use later clicks in the tested prefix.
The clock and role calibration is retrospective. Check the subset also
linked by #14, and a ±1 s change in tag alignment. Ambiguity about
source, echo or reception precludes attribution of intent.

Use trailing five-sample smoothed unwrapped tag heading, degrees,
and local 10 Hz ticks floored to click three on each device. Drop
nonfinite data, beyond #14 cutoffs and pitch magnitude above 60°
during the two-second history or B follow-up. A must turn ≥5° in
the preceding two seconds, each second ≥1° in the same direction.
B must vary by ≤3° throughout the preceding two seconds, including
the opening (extend B history to click one if earlier). Greedily
keep non-overlapping five-second B forecasts per tag. Count B's
five-second displacement ≥5° with A as following, ≤−5° as opposite,
the rest as neutral. A broader descriptive check uses A ≥2° and
both seconds same sign, B range ≤6°. A further coverage check
describes all usable links with nonzero A displacement, including
underway movement. Neither can rescue a failed strict test.

Predict following using the five nearest usable openings on other
dates (all movements allowed). Euclidean distance after dividing A's
absolute two-second turn and B's signed two-second turn relative to
A by 5°, pitches by 20°, absolute angular separation by 45° and
depths by 50 m. Use (followers+1)/(neighbours+2). Multiply odds
by 1.5 on accelerated openings. Compare Brier loss equally by date
against unchanged odds, an unconditional 1.5 multiplier and shifting
acceleration one case forward within date, cyclically. Report each
date, omissions, arm counts and row locators. A candidate needs ≥10
forecasts, both arms on ≥2 dates, both turn signs, a strict gain over
all three controls and a positive gain over unchanged odds after each
date omission. With adequate support, no overall gain over unchanged
odds fails. Otherwise inconclusive. An independent recount will check
eligibility and directions from source rows.

Replay with `python3 -I experiments/paired-turn-cue/turn.py S01.csv S19A.csv S06/`.
Keep original files external.
