"""Read three pinned sources. Keep only the fields needed for local comparisons."""
import csv,hashlib,zipfile,xml.etree.ElementTree as ET,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def files(folder):
    paths=[]
    for line in (ROOT/'inputs.tsv').read_text().splitlines():
        key,name,expected,url=line.split('\t')
        path=folder/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==expected
        paths.append(path)
    return paths

def book(path):
    with zipfile.ZipFile(path) as z:
        sheets=ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')
        assert sheets[0].get('name')=='allcodas'
        strings=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        header={}
        with z.open('xl/worksheets/sheet1.xml') as f:
            for _,r in ET.iterparse(f):
                if not r.tag.endswith('}row'):continue
                row={}
                for c in r.findall('{*}c'):
                    k=re.match('[A-Z]+',c.attrib['r'])[0]
                    v=c.findtext('{*}v')
                    if v is not None:row[k]=strings[int(v)] if c.get('t')=='s' else v
                if not header:header=row
                elif row.get('A'):yield {header[k]:v for k,v in row.items() if k in header}
                r.clear()

def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
