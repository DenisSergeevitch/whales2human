"""Recount the figures in ledger-pilot.md from records-check.csv: python3 -I tools/records_check_count.py"""
import csv
from pathlib import Path
T = list(csv.DictReader(Path(__file__).with_name('records-check.csv').open()))
hit = lambda X: f"{sum(bool(t['audit_first_fault']) for t in X)} of {len(X)}"
A = [t for t in T if t['review'] == 'approved']
C = lambda r: {t['commit'] for t in T if t['review'] == r}
print(len(T), 'review events on', len({t['commit'] for t in T}), 'commits;', len(C('approved') & C('changes_requested')), 'commits are in both groups')
print('requests to fix a broken row or missing record, flagged:', hit([t for t in T if t['asked_for_record_fix']]))
print('all requests for changes, flagged:', hit([t for t in T if t['review'] == 'changes_requested']))
print('approvals, flagged:', hit(A), '; of these for a row in a shared index table:', sum('README.md: line' in t['audit_first_fault'] for t in A))
