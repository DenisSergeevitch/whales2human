# Removing the reference creates 36 new joint decisions

[Independent rational arithmetic](recount.py) reproduces the [joint task](joint-plan.md). The primary rule issued 36 of 232 decisions with 22 correct. It withheld 151 for no shared candidate and 45 for several. After hiding the reference, 36 of the latter had exactly one candidate left. All 14 original wrong decisions persisted. The 22 correct decisions became empty.

| Rule | Atlantic correct / wrong / removal | Pacific correct / wrong / removal | Newly issued after removal, pooled |
|---|---:|---:|---:|
| Joint cross-path | 13 / 9 / 42 | 9 / 5 / 8 | 36 |
| Both individually unique and agreeing | 6 / 1 / 35 | 3 / 1 / 6 | 39 |
| Joint same-path | 19 / 14 / 51 | 8 / 7 / 12 | 42 |
| Separate directions | 49 / 31 / 129 | 18 / 16 / 36 | 118 |

Joint denominators are 181 Atlantic and 51 Pacific tracks. Separate directions double each denominator. Under individual uniqueness, 29 new false issues came from multiple common candidates and 10 from one common candidate blocked by alternatives in one direction. One Pacific week omission leaves this rule with zero decisions and undefined precision.

Primary removal acceptance falls from the separate 165/464 to 50/232. Omitting each ocean-week gives pooled primary precision 56.7–64.7%, coverage 14.4–16.5% and removal acceptance 15.9–24.6%. The fixed pace roster uses the full track. Hiding a later vector tests substitution within that roster only.

Run `python -IB experiments/ipi-rivals/recount.py full-tracks.tsv` with [@rskvazh's pinned #3412 table](plan.md). The [recount plan](recount-plan.md) uses the same tracks and no additional audio.
