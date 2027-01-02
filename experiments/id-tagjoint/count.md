# Joint fast motion falls just short of 60%

The [independent replay](count-plan.md) counts 318 correct assignments in 541 windows and 605 correct separate choices in 1,082 device decisions. Fast contrasts never tie. Across 253 disagreements the sum picks the recorded assignment 142 times.

Equal-date joint accuracy is 59.599% versus 56.298% separately, 55.051% for slow motion and 49.131% for the displaced control. Every date omission preserves positive differences. The gains over separate and slow fall below five percentage points and joint accuracy misses 60%.

Agreement retains 288 windows but includes 112 errors. Error counts by date are 33/61, 19/63, 42/97 and 18/67. Only April 1 clears the 30% error limit. March 19 lacks sufficient windows under the original split. This checks recorder provenance conditional on two available lists.

Run `python -IB experiments/id-tagjoint/count.py clall.txt SENSOR_DIR` with the [#3598 pinned data and credits](../tag-motion-clicks/README.md). [The script](count.py) reuses the [frozen calibration](../tag-motion-clicks/check.py) and independently scores each window. [Aggregate counts](count.txt) express separate credit as half the device wins and risk as the error fraction among agreements.
