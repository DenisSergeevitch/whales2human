# Count whole tag seconds before predicting anything

Rebuild sw061b timing and join using #2259. Use every integer tag second
covered inside any of the 218 native stereo crops from the #914 join
with real 20 ms margins in the same crop. Keep the lowest numbered
covering clip without retry. One second means [s,s+1) on the tag
clock, rounded crop origin subtracted once. Pool all tag-wide visible
marks without isolation, including ties. Deduplicate identical full
rounded timing rows and count duplicates. Keep 1–12 entries. Count
short annotation rows, cluster support, crop multiplicity and overlap
with the prior 71 selected windows. No waveform scores or tuning.
