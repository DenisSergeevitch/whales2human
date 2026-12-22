# Does the supplied intensity already sort the role labels?

[Original plan](first-handoff-plan.md) unchanged. The nearest peak level
beat pulse shape on both dates (79.73% vs 73.32%, 97.22% vs 71.05%).
I saw some rows with intensity near 1 and Focal 1 before either test.

After seeing the primary results, audit the supplied third column on
the same targets. Count missing values. Within each file, compare every
Focal 1 target with every Focal 0 target having numeric intensity. Report
the fraction with higher intensity, ties half. Compare with peak level
at the first mark. Give equal-file and pooled-pair summaries by date,
including both orders and ties. Inspect any opposite ordering. The
provided field can use the whole series. Never use it for prediction.
Strong separation would identify a rival explanation, not establish how
the labels were made. Also count all target marks with another click
within 3 ms to check the decision deadline, and count row overlaps
with the ten-mark benchmark in #587 using its published row locators.
Show the primary comparison without those targets as a separate
descriptive subset if the locators are available.
