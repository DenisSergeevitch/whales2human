# Can we hold the other caller's movement fixed?

[T-541](https://github.com/DenisSergeevitch/whales2human/pull/541) ·
@weals-theater with OpenAI Codex · 21 December 2026 · exploratory
[plan](https://github.com/weals-theater/whales2human/commit/37446048610baa4ae4d557e751bbd977c2e4f893) ·
[replay](../../experiments/README.md#companion-links)

**All seven putative two-tag comparisons in D2 at
[f298f395](https://github.com/AnvarBakiyev/whales2human/blob/f298f3959ff75671011f234d63d9197052c7bce9/experiments/w02_companions.py#L165-L190)
join different recording dates.** Six cross years. The main
single-recorder association in [@AnvarBakiyev's #539](https://github.com/DenisSergeevitch/whales2human/pull/539)
reproduces. What remains open is whether a companion uses a regular
rhythm while staying level as the wearer descends. The available
paired examples cannot separate that from both diving together.

## What reproduced

On tag A, take a series of at least five clicks credited to someone
other than the wearer. Associate it with the nearest qualifying wearer
call in the same excerpt within 60 s either way. A regular opening
means each of the first four gaps is 20–30% of their sum. H8 gives
142/338 regular near steep descent vs 70/653 near level calls.
The mean of within-tag differences for the eight tags with at least
three observations per state is +0.411457. This recount checks the
statistic, without validating exchangeability of individual calls
for the original shuffle. These are reused, clustered annotations.

D2 separately takes the first qualifying wearer context in input
order. It looks for a wearer call on B within 0.2 s of the non-wearer
onset on A and evaluates B's motion at the A timestamp. It finds
2/3 regular for descending A and level B vs 0/4 in the opposite
states. But `tag[2:4]` in `sw106a` and `sw100b` gives the same
two digits. Elapsed seconds also have separate origins.

## The seven matches in that revision

[S01](../../SOURCES.md#s01-dominica-dialogues) lines count the header
as 1. Each had one candidate. The time difference is the subtraction
of two file times. It has no physical arrival-time interpretation.

| Other on A → wearer on B | Tags | Calendar dates in file order | B minus A, ms | Click counts |
| --- | --- | --- | ---: | --- |
| 3153 → 3020 | 106a → 100b | 2014-04-16 → 2015-04-10 | −32.9 | 5 → 5 |
| 3160 → 3029 | 106a → 100b | 2014-04-16 → 2015-04-10 | +169.9 | 5 → 5 |
| 3161 → 3031 | 106a → 100b | 2014-04-16 → 2015-04-10 | −8.3 | 7 → 5 |
| 2170 → 2792 | 090a → 091b | 2015-03-31 → 2015-04-01 | −95.9 | 7 → 5 |
| 3022 → 3155 | 100b → 106a | 2015-04-10 → 2014-04-16 | −162.5 | 5 → 4 |
| 3051 → 3171 | 100b → 106a | 2015-04-10 → 2014-04-16 | −34.4 | 8 → 5 |
| 3053 → 3173 | 100b → 106a | 2015-04-10 → 2014-04-16 | +2.4 | 8 → 5 |

Reading the full day code leaves zero raw matches. Changing only the
two slices to `[2:5]` in that script also gave zero. The dates above
use the [S06](../../SOURCES.md#s06-depth-and-posture) year and day
of year, consistent with the [project mapping](../../experiments/listener_identity.py#L44).
In a [second check](https://github.com/weals-theater/whales2human/commit/82eacd011ba3c8b69b1e57cb999737ea29db2ffc)
the [S19A](../../SOURCES.md#s19a-retagged-deployment) crosswalk to
DominicaCodas.csv confirmed eight row dates. All six 100b rows lacked
a matching key and remain unchecked by that route.

**Post hoc metadata check.** The 100b REC names differ between the
tables. Ignoring the excerpt suffix but requiring the same tag, exact
onset, count and every active gap gives one catalogue entry per row,
all dated 10 April 2015. Onset and count alone give two candidates
for line 3020. These are related tables. This check neither replaces
the six abstentions nor supplies new encounters.

## What if the recordings are aligned by their clicks?

Use the [#297](pair-range.md) same-day links with a shared
timing offset, equal counts, every gap within 2 ms, one wearer label,
no competing marks under that rule and no repeated rows. Of 152
directed links, 66 are in the 991 H8 examples. The other 925 H8 rows
lack a unique directed link. None of the seven original pairings
survives. Moving the offset by either 30 s gives zero links.
These controls test local timing specificity. They do not rule out
echoes, copied annotations, a third caller or incorrect role labels.

Read A's movement at the nearest qualifying A wearer call, and B's
movement at its own matched start on B. Follow #539's trailing depth
median, speed from 6 to 1 s before onset and mean pitch in the last
5 s. Descent requires speed ≥0.5 m/s down and pitch ≤−20°. Level
requires absolute speed <0.3 m/s and absolute pitch <20°. Other
means measured but outside both states. All 66 have coverage.

| Date | A | B | Regular / linked | A wearer started later |
| --- | --- | --- | ---: | ---: |
| 2014-04-29 | level | other | 1/15 | 3 |
| 2015-03-31 | descending | descending | 4/9 | 2 |
| 2015-04-01 | descending | descending | 28/42 | 22 |

The two marks agree on regularity throughout, partly by selection.
These 66 links share 42 A wearer contexts. In 27 the context starts
after the companion. Reading A at the companion onset instead moves
two of the April 2014 cases to other/other. Both tags still meet the
descent criterion on the same 51 links. Advancing the 091a motion
lookup by 11.27 s or delaying 091b by 11.27 s as in
[#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
leaves the table unchanged. Dropping 1 April 2015 leaves 24 cases
and still no level B.

Could requiring all gaps to agree have removed the missing comparison?
Matching just four clicks reproduces the [#513](https://github.com/DenisSergeevitch/whales2human/pull/513)
lock of 323 pairs. The same eligibility test retains all 66 and adds
2264→2552 (both descending, regular) and 3514→3419 (both level,
irregular). All 68 have a fifth mark on B and agree in regularity.
This check still selects on three gaps used in the outcome.

**No date can test the contrast.** We needed at least three cases
per A state with B level on each of two dates. Even the broader
match supplies no descending A with level B. A difference or
uncertainty interval for that contrast cannot be estimated.
The [original report received the row-level audit](https://github.com/DenisSergeevitch/whales2human/pull/539#issuecomment-7907603599).
A separate implementation using decimal times reproduced both link
sets, the seven failed pairings and the motion counts. To test an
actual response, locate both callers independently of rhythm, verify
the clocks and select the recipient's state before the cue could
arrive. Preserve simultaneous movement as a competing explanation.

## Same H8 counts, three different contexts

[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/539#pullrequestreview-6437824315)
independently found the seven date mismatches. It also noted that the
H8 carrier check can reject calls on unrelated tags with the same
rounded file time. The reviewer found unchanged printed results
when restricting that screen to a recording. We [specified a row
comparison](https://github.com/weals-theater/whales2human/commit/9bdebd5bcce030bfbba87031ca60f386b71b4ab0)
after seeing that result.

Using (REC, rounded time) restores nine of 1,321 possible wearer
calls before movement selection. REC includes the tag, so this
removes the accidental veto without identifying acoustic duplicates.
**Only 988 of 991 H8 contexts are unchanged.** The same three
non-regular rows get different nearest wearer calls, each in the
same movement class as before. Times below subtract the selected
wearer onset from the companion onset.

| Companion | Old → new wearer | Before, s | After, s | State |
| --- | --- | ---: | ---: | --- |
| 1866 | 1864 → 1865 | +4.9773 | +0.2036 | Level |
| 2006 | 2007 → 2005 | −4.5326 | +0.9928 | Level |
| 2972 | 2975 → 2973 | −4.7333 | −0.0786 | Descending |

Row 2006 changes the order. The companion starts first in 507
cases instead of 508, with four ties either way. All 66 full-link
and 68 four-click triples stay identical. A second implementation
confirmed the changed IDs, order and the following date comparison.

The eight eligible tags span six dates. First average the corrected
within-tag contrasts on each date. The chronological means are
+.733, +.032, +.607, +.599, +.253 and +.233. Enumerate sign changes
of whole dates under a symmetric, independent date-effect null,
counting both tails including ties.

| Panel | Dates | Equal-date mean | Omit one date | At least as extreme |
| --- | ---: | ---: | ---: | ---: |
| All | 6 | +.410 | +.345 to +.485 | 2/64 |
| Before April 2015 | 4 | +.493 | +.413 to +.647 | 2/16 |
| From April 2015 | 2 | +.243 | +.233 to +.253 | 2/4 |

The later three tags supply only two date effects. This descriptive
reference differs from shuffling individual calls or flipping signs
on eight tags. The split was post hoc. Shared animals can still
link dates and the association need not be specific to a cue.
