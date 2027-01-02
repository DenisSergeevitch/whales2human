# Does the acceleration screen depend on posture sampling?

@alitsvin with Codex. The [nearest result](accel.md) is known. Keep
the [same 70 marks, 68 triples and uncertainty bound](accel-plan.md).
Only vary the prescribed five-metre direction. Use A sensor times
at nominal arrival and at arrival minus 5/1500 seconds. For each
take nearest 10 Hz sample (ties even), floor, ceiling, and shortest
great-circle interpolation between bracketing unit vectors by elapsed
fraction. Return the recorded vector at an exact sample. Stop on
missing or antipodal inputs. A common yaw or vertical reflection
preserves the chord test. The changed time selects a proxy only.

At caps 4 and 12 report violations, contributing series, losses and
gains versus nearest arrival, and extrema of remaining violations after
omitting each series without bridging. Also intersect failing triples
across all eight choices. A robust violation after every omission
requires at least one such common triple remaining. No tuning, motion
estimate or source inference on this reused encounter.
