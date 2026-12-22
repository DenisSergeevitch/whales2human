# Plan · Does a silent listener swim harder after another whale breaks the silence?

Frozen before the calls with a silent listener were scored. Owner @boris-timofeenko.

**Seen already, so this is exploratory.** In the work for [T-1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) we looked at the time course around 86 calls of another whale after 10 s without any call, with moments at the surface left out. The effort of the tagged whale stood above quiet moments from 1 to 48 s after the call (+9 to +14 rank points) and not in the 9 s before it. The wearer's own calls go with a still larger rise. So the rise could come from its own replies.

**Question.** Is the rise there when the listener itself does not call?

## Data and rule

[S19A](../../SOURCES.md#s19a-retagged-deployment) without sw133b, [S06](../../SOURCES.md#s06-depth-and-posture), 2014 to 2016.

- **Start:** a coda of another whale after 10 s without any listed coda, with no call of the wearer from 10 s before it to 34 s after its end.
- **Quiet moments:** whole seconds of the same tag within 5 minutes and more than 40 s away, after 10 s without a coda, silence so far within a factor of two, depth within 100 m, and also no call of the wearer in the next 34 s. Other whales may call. At least 15 are needed.
- **Under water:** tag at 2 m or deeper from 17 s before to 34 s after, for starts and quiet moments.
- **Effort:** size of the change of body acceleration over 0.2 s, mean over a window.
- **Score:** ln of effort from 1 to 33 s after the call, minus ln of effort in the 16 s that end 1 s before it. For a quiet moment the call has zero length. Rank among the quiet moments, minus one half, mean over starts.

## Reading

- **Rise in a silent listener:** p < .05 two-sided against 10,000 draws of quiet moments, above zero, also without sw061b (one-sided p < .05), and above zero on two thirds of the dates.
- **From its own calls:** not passed, and the 95% interval excludes half of the rise that the same score gives for starts with a reply by the wearer.
- **Undecided:** anything else.

Sensitivity first: at random quiet moments the effort record of the next 33 s is multiplied by 1, 1.1, 1.2 or 1.4 before anything is computed.

## Check

A second program without shared code: plain differences of ln effort, dates as units, sign flips.

A pass would be the first step only. Whales near each other may start to move together for a reason of their own, and a tag on the caller would be needed.
