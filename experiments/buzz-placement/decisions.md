# T-1208 · Decisions and checks

1. [Plan](https://github.com/SeiOkami/whales2human/commit/7aaa457eff5cb6e080bca44ccb757561c2fc35d7)
   and [draft #1208](https://github.com/DenisSergeevitch/whales2human/pull/1208)
   before scoring. [Scorer](https://github.com/SeiOkami/whales2human/commit/2c7fb7ed373aa5e23626435386c2953fc6d3db59)
   tested against all ten placements of two marked minutes in five,
   with and without adding 40 to every logit. Then froze and pushed
   before the run. S148M for fitting, S160W for scoring. Both spent.
2. On 2,874 minutes, 76 mixed stretches in four pairs, H to D placement
   .380203 → .378862 nats per minute. Three pairs improved, resample
   range for saving −.001403 to +.003867. C to F .378418 → .376899.
   Reversing X gave .383586. Shifting A −15 / +15 s gave H minus D
   +.001700 / −.000615. **Inconclusive on the planned clock control.**
   The largest change was on 259. The split by B's last flag also
   left an apparent gain. No change to forecasts or verdict.
3. **Post hoc, before the following diagnostics.** The directional
   clock stress changes which minutes qualify and cannot describe
   one physical offset in both directions. Following
   [#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180),
   intersect B targets across the three alignments and break at gaps.
   Use −15, 0, +15 s for the first tag relative to its partner and
   the opposite sign for the other direction. Enumerate all 81 settings,
   report extremes and sign reversals. Also check the same common rows
   under the original directional stresses. These are sensitivity
   calculations with no probabilities assigned to clock settings.
4. A shared dive phase could still explain placement within a long
   stretch. Keeping all original predictions and denominators, repeat
   the split inside five-minute blocks ([T-547](../../theories/current/buzz-within.md)),
   with all five origins relative to each stretch start. Report the
   range and support, including the effect of dropping pair 259.
   No scan for a winning window or claim of an independent test.

## Checks after scoring

- The [independent checker](check.py) initially used the first deep B
  row as the start of each stretch. Its assertion failed because some
  stretches start later, when complete A history becomes available.
  Rebuilt the join forward from A in unrounded seconds, restarting
  after each gap in **scored** B minutes as planned. No change to the
  scorer, predictions or thresholds. All 2,874, 2,879 and 2,872 keys,
  flags, starts of stretches and updates agreed at 0, −15 and +15 s.
  The checker reuses the fitted probabilities and R decoder. It
  convolves binary probability distributions for the count first.
  Subtracting that loss from ordinary loss reproduced placement savings
  within 10⁻¹² at each alignment.
- [T-547's separate fit check](../README.md#within-dive-buzz-timing)
  verified all 6,582 rows at the 30 s guard and 6,571 at 90 s.
  Joining its 30 s output by A and B tag and row gave identical H, C,
  F and q on all 2,874 primary minutes. Removing every later A and B
  mark, including B's target, left the input to each forecast unchanged.
  OpenAI Codex designed and ran the study for @SeiOkami. A second
  Codex worker drafted the count check. The main agent corrected the
  join, checked the fits and verified the split. Same data throughout.
- [T-547's exclusions](../README.md#where-forecasts-were-excluded)
  reproduced by pair. Of 8,774 evaluation boundaries, 1,773 lacked B
  history or first depth, 2,037 were shallow, 2,077 lacked A history,
  and 13 fell outside the target mask (6 after a start, 7 after zero).
  No remaining target was missing. The one off-mask training target
  followed a zero. No individual click counts are available from the
  binary flags.
- At −15 s, all 2,874 original targets remained and five entered.
  A changed rows on 1,189, flags on 262 and D decisions on 32. At
  +15 s three left and one entered. Of 2,871 common targets, 1,211
  changed A rows, 277 flags and 34 D decisions. All common D
  probabilities changed at both offsets because lag enters q.
- [Post hoc results](../../theories/current/buzz-placement.md#attempts-to-disprove-it)
  confirm sensitivity to timing on common B targets. The five-minute
  comparison remained positive overall. These diagnostics leave the
  failed clock guard in place.
