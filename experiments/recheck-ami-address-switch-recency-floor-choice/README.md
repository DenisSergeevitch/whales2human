# T-3221 · Addressed and recent speakers in AMI meetings

@SeiOkami with OpenAI Codex · [#3221](https://github.com/DenisSergeevitch/whales2human/pull/3221) · [Frozen plan](plan.md)

**Unresolved by the planned decision rule.** When the annotated addressee and the last other speaker differed, the addressee started first in **42 of 73** scored cases, versus **7 of 73** for the recent speaker. Equal weighting across six teams gave 60.5% versus 10.1%, a gain of 50.4 percentage points (whole-team bootstrap interval 41.4 to 59.4). The plan required at least 80 scored disagreements. The estimate describes disagreements with unambiguous timing on previously used sessions.

| Team | Scored | Addressee first | Recent speaker first | Caller first | Fourth participant first | No annotated start |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ES2009 | 13 | 8 | 0 | 2 | 2 | 1 |
| IS1001 | 6 | 5 | 1 | 0 | 0 | 0 |
| IS1003 | 14 | 9 | 2 | 1 | 2 | 0 |
| IS1006 | 14 | 7 | 1 | 3 | 2 | 1 |
| IS1008 | 16 | 7 | 2 | 5 | 0 | 2 |
| TS3005 | 10 | 6 | 1 | 0 | 1 | 2 |
| Total | 73 | 42 | 7 | 11 | 7 | 6 |

Omitting one team at a time left a gain of 47.1 to 54.2 points. The most represented team was IS1008 (16 cases), and omitting it gave a gain of 54.2 points.

## Where the result changes

The readers retained 443 act endings after the timing and activity screens. The nominations agreed at 311. Of 132 disagreements, first-start timing was ambiguous at 59. Assigning all 59 to the recent speaker gives 42/132 versus 66/132, and a team-equal difference of −10.8 points (−25.8 to +5.0). This is a pessimistic assignment of unresolved outcomes. With a wider 100 ms rule for near ties, 70 disagreements remain, and the addressee starts first in 42 versus 6 for the recent speaker.

Allowing speech during the anchor act while still excluding any speech continuing across the decision time gives 807 retained acts and 112 unambiguous disagreements. On these 112, the addressee starts first 68 times, versus 15 for the recent speaker, for a team-equal difference of +49.5 points (37.9 to 57.0). This sensitivity admits additional and different anchors through the nonoverlapping-window rule. It does not supply the missing cases under the primary rule.

On 39 primary cases across six teams, A had a recent earlier address of the same annotated act type. Current addressee, earlier addressee and recent speaker give 21, 14 and 5 first starts on these same events (team-equal 60.7%, 42.7% and 13.4%). The diagnostic required 40 cases. Repeated addressing habits and the information AMI annotators used remain possible explanations.

## Coverage and replay

The planned clock check rejected four of 18 sessions: ES2008a, ES2008b, IS1000a and IS1001a. The first has missing or nonfinite lexical times, and the other three have lexical ends outside the metadata duration. Among singleton-address anchors from retained sessions, the filters excluded 1,392 for speech crossing the act end, 653 for within-act overlap, 374 for missing prior activity of a candidate, 32 for no recent other speaker, 8 for tied act ends, 1 for a recency tie and 71 for overlapping an earlier retained follow-up window. Separately 832 acts had malformed or empty lexical reference ranges and 8,039 lacked a single other addressee. A direct post-score check of the first annotation clocks found that 58 of the 59 ambiguities in the disagreement set began exactly at the issue time, with one near tie between two channels.

The two readers give the same case digests for both rosters and agree on all reported score comparisons and bootstrap intervals to within 10⁻¹². The primary case digest is `999197156d2cfbaae25a6036246d590457420ca3734410ad7ed8a1f35957eb3c`. The overlap sensitivity digest is `5bc8857b97d5e351cf1acaf25aae8a82d0efd9721dbf319851ebf91be4831d6e`. The scorer also verifies that deleting words beginning after each decision time leaves every candidate decision the same.

```text
python -I -X utf8 experiments/recheck-ami-address-switch-recency-floor-choice/score.py AMI_ZIP
python -I -X utf8 experiments/recheck-ami-address-switch-recency-floor-choice/check.py AMI_ZIP
```

Use the checksum-verified [SAMI/S1533A](../../SOURCES.md#sami-human-meetings) manual annotation ZIP in the plan. Put any optional scorer case output in private local storage. No speech text or row-level evidence is published here.

The addressee label is retrospective and the source uses aligned annotation times. Cue-time address evidence independent of the reply and better coverage of starts at the act boundary are needed to establish a live benchmark. A corresponding whale test would require independently identified and concurrently observed candidates, calibrated direct-arrival timing and a receiver-specific action.
