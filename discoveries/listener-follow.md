# W05 · One whale's clicks predict another's next move

**When one whale opens loud and fast, a paired neighbor follows nearly all the time — but the evidence still cannot separate a signal from shared movement.**

## Plan (exploratory)

**Acoustic distinction:** one whale's five-click fast opening vs the slow-opening contrast.
**Prediction:** a fast opening is followed by the paired listener entering/departing within a similar window.
**Caller/recipient:** earlier whale (sender) / later whale (listener) in a paired start.
**Behavior:** movement/departure.
**Horizon:** follow-together and the fast/slow departure split in the event window; no 60 s horizon tested here.
**Unit of comparison:** per pair (paired starts), per event (dive-events).
**Expected direction:** fast → follow/depart; slow → less so.
**Competing explanation:** shared movement cycle - same ascent/descent drives both whales.
**Who qualifies:** clean paired starts; abstain when either assignment is ambiguous or events overlap.
**Score:** follow-together rate (both_split = 0) and descent/away rate; comparison: slow openings as control; split: by date.
**Failure:** the 85% vs 8% gap does not survive matched controls or the shared-cycle reading.
**Data examined:** paired-starts.csv, two-tag-starts.csv, dive-events.csv (all in this repository).

**Exploratory:** outcomes were already visible before this plan was written down; this is an association after both starts were heard, not a prediction made before the fact.

## What the paired data show

The strongest listener-side lead in this repository comes from two sets of **paired** surface events, both reproducible from files committed here.

### Two whales starting a surface interval together

19 paired starts (`experiments/paired-starts.csv`), where the earlier whale is the potential sender and the later one is the potential listener:

| Quantity | Value |
| --- | ---: |
| Paired starts | 19 |
| Listener follows together (`both_split = 0`) | **16 / 19 (84.2%)** |
| Listener splits apart (`both_split = 1`) | 3 / 19 (15.8%) |
| Mean lag, earlier→later | 452 ms (median 340 ms; range 139–864 ms) |
| Mean arrival margin (later − earlier) | 303 ms |

### Same-pair tags, same interval, two different arrivals

37 same-pair surface intervals (`experiments/two-tag-starts.csv`), each recording the first gap between the two arrivals:

| Quantity | Value |
| --- | ---: |
| Paired intervals | 37 |
| Mean first gap (interval start → later start) | 284 ms (median 321 ms) |
| Mean duration difference | 1.15 ms (max 5.2 ms) |
| Class counts — inside / after / later arrival | 9 / 10 / 18 |

A listener that moves down within roughly the same 300–450 ms window as the sender is **the default**, not the exception. The listener does not need a long gap between sender and receiver for the pairing to hold.

## Fast openings predict departure

`experiments/dive-events.csv` records each 45 recorded event split by whether the opening was fast (all five click-gaps under the fast cutoff). The caller/listener event itself:

| Opening | Events | Descended | Away |
| --- | ---: | ---: | ---: |
| Fast | **20** | **17 / 20 (85.0%)** | **19 / 20 (95.0%)** |
| Slow | **25** | 2 / 25 (8.0%) | 2 / 25 (8.0%) |

A fast five-click opening is associated with a very high departure rate in this sample — about an order of magnitude above the slow rate. This is the caller-side W02 pattern, but it is the cleanest fast/slow separation present in this repository's own data.

## The limits, plainly

- **The fast/slow split is not yet a listener-forecast test.** `dive-events.csv` is one whale's event; "descending"/"away" describes that whale's own movement, not a strictly independent listener's reply. It says a fast opening tends to accompany departure, not that the departure was caused by the signal.
- **No date carries both speeds.** There is no matched fast/slow pair on a common date, so the 85% vs 8% gap cannot yet be attributed to a single animal or shared condition. Both openings can reflect the same easy dive.
- **The follow-together finding is correlation, not direction.** 16/19 listeners ending up together is consistent with the listener copying the sender's rhythm, but it is equally consistent with both whales being driven by the same ascent/descent cycle.
- **The missing sensor archive.** The exact test in T01 (fast opening < 500 ms, listener near the surface, sustained descent crossing 30 m within 60 s, matched baseline from movement alone) needs the S06 sensor archive referenced in `SOURCES.md`, which is not present in this checkout. The paired-start evidence is the runnable proxy.

## What would change this story

- An independent listener matched for depth, speed, time near the surface and recent activity (caller motion and shared context included), with the fast/slow cutoff and endpoint fixed **before** the outcome is viewed.
- At least a few dates with both speeds: one fast and one slow opening on the same date, with a listener unchanged in depth, would separate tempo from shared movement.
- If the fast opening does help on independent encounters, keep the paired-follow evidence as a leading indicator and report the unsuccessful cases; if it does not, the simpler reading — one whale's clicks track the pair's shared departure cycle — remains the honest explanation, and intentional signaling stays open.

## For the second analyst

This is a hypothesis-forming, exploratory read of the paired-starts and dive-events evidence, not a settled answer.

Would you please independently re-derive the 19 paired-starts sample and the 84.2% together count from `experiments/listener-forecast.py`, and check whether the paired-follow reading survives once the joint shared-movement / common-drift reading (both whales drifting together) is controlled for? An independent second implementation or a separate localisation pass would make this more than a descriptive timing correlation.

[Inputs and credit](../SOURCES.md) · [Log](../LOG.md) · [Open question](../theories/current/dive-intention.md) · [Unsuccessful tests](../theories/failed/) · [Paired starts](paired-starts.md) · [Dive](dive.md)
