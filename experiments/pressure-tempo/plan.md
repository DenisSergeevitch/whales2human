# Plan · Does depth change the length of a call?

Frozen before any call length was compared with depth. Owner @boris-timofeenko.

**Idea.** Our tests read the pace of a coda as something the whale chooses. Clicks are driven by air inside the head, and air shrinks with pressure: at 100 m it takes about one eleventh of its surface volume. If pressure alone changes the pace of a call, then two whales at the same depth would sound alike without copying each other, and pace would forecast movement because it already carries depth. That is a rival for tempo matching and for the fast opening in [W02](../../discoveries/dive.md).

**Two explanations.** Body: the same whale makes the same rhythm at a different length when it is deeper. Choice: length does not follow depth once whale and rhythm are fixed.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment): `Tag`, `Date`, `TsTo`, `Duration`, `guy_coda_type`, `Focal`, `IDN`. sw133b is left out because its `Focal` flag is unusable.
- [S06](../../SOURCES.md#s06-depth-and-posture): depth `p` at the first click on the same tag.
- Seen so far: how many calls of each type each wearer made and at which depths. The type labels `5R1`, `5R2` and `5R3` differ in pace, so conditioning on them would hide the effect. No length was looked at against depth. All dates are spent on other questions, so results are exploratory.

## Measure

- **Stratum:** one wearer and one rhythm. The final digit of `R` types is dropped, so `5R1` to `5R3` are one rhythm. `1+1+3` and similar types stay. Irregular `i` types are left out because they mix click counts. A stratum needs 8 calls and a standard deviation of log10 pressure of at least 0.1.
- **Pressure:** log10(1 + depth/10 m), which is 0 at the surface, 0.30 at 10 m and 1.04 at 100 m.
- **Score:** least-squares slope of ln(duration) on pressure within each stratum. A date's score is the mean of its strata weighted by their sum of squares in pressure. Dates count equally.
- **Test:** mean date slope, two-sided sign-flip test over dates, and a 95% t interval.

A slope of 0.047 is a 5% change in length between the surface and 100 m. We call that the smallest change worth knowing.

## Verdicts

- **P1, primary.** The mean slope differs from 0 with p < .05. *Depth matters.*
- If P1 fails and the whole interval lies within ±0.047: *no change worth knowing.*
- Otherwise *inconclusive*.
- **P2, guard on time.** With call time added as a linear term in each stratum, the slope keeps its sign and at least half its size. Otherwise drift through an exchange may explain P1.
- **P3, own body.** Calls of other whales, in strata of tag, `IDN` and rhythm, follow the *wearer's* depth less than the wearer's own calls do (difference in the direction of P1, paired by date). If they follow it equally, the setting or the mood of the group explains P1, not the caller's own air. Rows without a known `IDN` are left out.
- **P4, use.** Leaving one date out and shifting ln(duration) by the slope from the other dates lowers the squared error of a stratum's calls around their mean by at least 5%.

## Amended before any result

`IDN` is 0 on every row of another voice, so P3 cannot use it. P3 strata are tag and rhythm with all other voices pooled. A mixture of voices adds noise, so a difference in P3 is harder to read than planned.

## Added after the first result

Codas credited to the wearers of two tags are left out, both copies, as the repository's data rules require. The plan had missed this.

## Checks

A second program uses no regression: Kendall's rank correlation of length and depth within strata, averaged by date in the same way. It must agree with P1 in sign and in verdict at p < .05. We also leave out the date with the most calls and repeat P1 without calls above 5 m, where the depth sensor and waves matter most.
