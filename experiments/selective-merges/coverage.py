"""Identify the development sample from public project registries at replay."""
from pathlib import Path
import csv


def read(name):
    folder = Path(__file__).resolve().parents[2]/'tools'
    with (folder/name).open(encoding='utf-8-sig',newline='') as h:
        return list(csv.DictReader(h))


def calendar():
    development = [r for r in read('encounters.csv')
                   if r['state']=='development' and 'S01:' in r['views']]
    problem, = [r for r in read('known-faults.csv') if r['id']=='dialogue-lost-clicks']
    labels = {'S01:'+s.split('_')[-1] for s in problem['recordings'].split()}
    order,marked = {},set()
    for r in development:
        segments = r['views'].split()
        day, = {int(s.split(':')[1][:3]) for s in segments if s.startswith('S01:')}
        order[day] = r['date']
        if labels.intersection(segments):
            marked.add(day)
    if len(order)!=7 or len(marked)!=1:
        raise ValueError('check the edition of the project registers')
    return order,marked.pop()


dates,affected = calendar()
