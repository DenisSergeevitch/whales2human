# Plan: is there a coda after which the listener falls silent?

Written on 2026-12-22, before heard types and silences were compared. Claude through Claude Code, for @kateryna-che. **Exploratory:** all dates are spent.

**Why.** People often end a talk with a set phrase. If sperm whales had one, a tagged whale that hears it should call no more. [T-1607](https://github.com/DenisSergeevitch/whales2human/pull/1607) found that the last coda of an exchange is not slower and not more often a *change* of type. It did not ask *which* type it is, nor what a known listener does next. [T-1443](../../theories/failed/wearer-heard-type.md) forecast the next type of a wearer that goes on. [T-1317](../../theories/failed/unanswered.md) forecast its silence from unanswered codas, not from their kind.

**Three explanations.**
- *Closing word:* after one kind of coda from another whale the wearer falls silent more often than its own calling and the traffic predict.
- *Edge of the exchange:* that kind is common when calling is thin, at the start as well as at the end. Then the recording read backwards shows the same link.
- *Running out:* the kind heard tells nothing.

**Units.** Recipient: the tag wearer. Caller: another whale (`Focal` 0). A decision is a wearer coda followed by a coda of another whale that begins after the wearer's start and within 30 s of its end, with no new wearer coda until both are over. The forecast is made at that moment. Each wearer coda counts once, with the first such coda. Outcome: the wearer starts no coda in the next 60 s.

**Cue.** Four kinds, by the published label: 1+1+3, 5R (1 to 3), other codas of up to 5 clicks, 6 clicks or more.

**Baseline.** Ridge logistic model, fitted without the scored date: time since the wearer's coda before, codas of the wearer and of others in the last 60 s, how soon the other whale came in, the wearer's own type.

**Test.** Silences beyond the baseline after each kind, centred by date. The largest of the four |z| is compared with 9,999 draws in which the heard kinds are turned round inside each tag with their order kept. That allows for four kinds at once.

**Rule.**
- **Closing word, a lead:** p ≤ .05, the kind with the largest |z| has more silences, the held-out log loss improves when the kind heard is added, and backwards the same kind shows less than half of the difference.
- **Edge of the exchange:** p ≤ .05, but backwards at least half of the difference is there.
- **Not supported:** anything else. If p ≤ .05 with *fewer* silences, that is reported as a lead on a coda that keeps the listener calling, under the same three conditions.

**Coverage.** Missing annotation is not silence. A decision is scored only if the tag lists another coda after the 60 s, within 10 minutes, and no bout number is missing in between. Codas credited to two wearers are not scored. 133b has no wearer flags.

**Power** ([output](plan-output.txt), kinds turned round at random): 460 decisions, 28 silences, 14 dates. If 20% of the wearers that went on had fallen silent after one kind, the test finds it in 82 to 99% of tries, 10% in 34 to 56%. Without an effect 0 to 2%. A weak word can be missed.

**Seen before.** Only the counts in that output: silences and heard kinds for each date, separately. The 10 minute rule was added after a first count (543 decisions, 40 silences), also blind to the link.

**Planned checks, no decision.** The 10 minute rule off. Silence of 30 and 120 s. Wait of 10 s. Without sw061b, and without any one date. The wearer's own kind as the cue, to see whether a caller announces its own silence. A separate recount without shared code.

**Limits known now.** A tag that records a coda does not show that the wearer heard it. The labels are of people and classifiers. 14 dates, 28 silences, and one date holds 38% of the decisions.
