# Research lock and repository history

The working analysis froze [its plan](PLAN.md) before opening target interval values or counting eligible target outcomes. The intake used region, year and grouping metadata. The development fit then ran by itself and saved its [output](training-expected.txt) before the target replay. The recorded SHA-256 values are in [PLAN.sha256](PLAN.sha256) and [TRAINING.sha256](TRAINING.sha256).

The original pre-score `within_coda.py` had SHA-256 `dc191d94a47b51c4802cd60731750550d50225a002b4dce62fcdad23ecf19a4d`. It read two constants from the development pilot's `baseline/shared_rhythm.py`, SHA-256 `01d8cbfbe3e34c213310acd410ee20dc84d9c3cb83729fe9f634ea0554e185a1`. The repository replay inlines those constants so that it can run on a clean checkout.

This branch imports the saved research artifacts after scoring. Its commit order preserves the logical sequence of the work. The hashes identify the retained artifacts, and the timing of the research lock comes from the working analysis record.
