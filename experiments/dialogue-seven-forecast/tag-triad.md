# IX · Three physical tags, one conditional encounter

**Do not score intended recipient or movement.** The 27-tag attachment register has only three three-tag days. Two lack a third clock; the remaining day offers a nominal 16,346.25 s (4 h 32 min 26 s) of overlap and 37 clean own-coda windows after a focal-only identity sensitivity. Only one encounter and seven five-minute bins. Even resolving both missing clocks yields at most three candidate encounter dates in this release, below the frozen ten-date gate.

[Plan](tag-triad-plan.md) public at b3f8bc3a before the count. Research owner @hey-dmitri with ChatGPT; independently reconstructed interval exclusion and counts with SQLite; repeat byte-identical. Inputs and exact source hashes in the plan. Credits: Jacobs et al. / DSWP S06 (CC BY 4.0), #1632/#1953 attachment estimates, Marques et al. and original tag teams S429C / #429 timing, #2023 S1645B photo-ID metadata, Assayag et al. S19A. No sensor samples, click records or source rows published. All deployments reused; not independent replication.

| Date | Deployment tags | Timing/identity support | Outcome |
|---|---|---|---|
| 2015-03-02 | 061a/b/c | 061a clock not established (#1362) | unresolved |
| 2015-03-19 | 078a/b/c | three different photo IDs; offsets from earlier coda clock, 078a no own camera fit, 078c one fit; c pre-skip only | nominal overlap |
| 2015-03-31 | 090a/b/c | 090c clock not established (#1362) | unresolved |

On the 078a clock the nominal common attached interval is [2466.84,18813.09] s. Pre/post 60 s and margin of 60 s reduce available central time to 16,106.25 s before accounting for coda length. Attachment endpoints are estimated and raw continuous sensor coverage is not checked. These are not verified listener windows.

| Wearer tag | Raw focal marks | Valid | Clean | In-window, focal-ID sensitivity |
|---|---:|---:|---:|---:|
| 078a | 70 | 70 | 33 | 22 |
| 078b | 9 | 9 | 9 | 9 |
| 078c | 22 | 22 | 17 | 6 |
| Total | 101 | 101 | 59 | 37 |

**Identity interpretation sensitivity, explicitly added after the initial count.** The initial code required the entire tag's IDN set to be exactly the photo ID. Because all nonfocal marks use IDN=0, it returned zero anchors; that literal stricter result is retained in JSON. Inspection showed that all 101 focal marks have their wearer's photo ID and all 153 nonfocal marks have IDN=0. Restricting the identity check to focal marks, the more relevant interpretation for the caller, gives the 37 above; unchanged at 0, 60 and 120 s margins. No date gate changes. This is not a claim that the nonfocal marks have been assigned to the other wearers, or that the clocks are exact. Photo IDs provide distinct wearer attribution but weak clock validation. Neither candidate receipt nor direct physical position nor continuous 60 s histories/outcomes have been verified.

**Next evidence requirement.** Ask the source team through the repository's normal coordination process for independent synchronization and identity/attachment verification for 061a and 090c and more distinct multi-tag dates, or comparable multi-array tracks with uncertainty and independent cue assignment. For 078, check the raw corrected S06 records against the common interval, the clock discontinuity and potential prior transitions before attempting any future model. Do not select movement thresholds on this sole encounter and call it replication. No forecast fitted, no change to earlier negative/inconclusive endpoints or discoveries. No inference of intended recipient, shared action or communication meaning.

## Replay

See [README](README.md#three-physical-tags-opportunity-audit). The three textual inputs are from the pinned upstream commit in the plan, not untrusted executed code. Normalize newline to LF and exactly one final LF. Python standard library only. Primary hashes the four input files and checks published offsets as text. Independent SQL check reconstructs eligibility, including the focal-only sensitivity, without importing the primary implementation.
