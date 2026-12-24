# Fixed veto on middle files

Select one further file per UTC date with at least three files
in the #443 repeat list. Use the zero-based index n//2 after sorting
by filename within date. No replacement for missing trials. Repeat
the identical #1668 selection and first-channel analysis with the
timing and spectral gates of 606e62e0d. Reject candidates before
choosing the nearest spectrum. Require >=90% precision on calls,
>=30% correct coverage and <=5% acceptance after masking, using
date-mean correct and wrong fractions for the precision ratio.
Require at least 50 trials across five dates, and report pooled,
non-overlap and station results separately. Files differ but dates
may overlap. The original #443 work already studied these files.
