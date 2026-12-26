"""Copies the table without its last column, so that made-up whales can be laid on the real recording hours.

    python3 -I hours.py presence.xlsx > hours.csv"""
import re, sys, zipfile
import xml.etree.ElementTree as ET
ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
z = zipfile.ZipFile(sys.argv[1])
text = [''.join(t.text or '' for t in si.iter(ns + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
keep = None
for _, el in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
    if el.tag == ns + 'row':
        row = {}
        for c in el:
            col, v = re.match('[A-Z]+', c.get('r')).group(), c.find(ns + 'v')
            if v is not None and (keep is None or col in keep):
                row[col] = text[int(v.text)] if c.get('t') == 's' else v.text
        keep = keep or [k for k, v in row.items() if v != 'sperm_whale']
        print(','.join(row.get(k, '') for k in keep))
        el.clear()
