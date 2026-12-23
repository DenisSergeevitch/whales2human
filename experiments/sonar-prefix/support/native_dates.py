import collections,itertools,posixpath,re,struct,sys,xml.etree.ElementTree as ET,zipfile

def historical_dates(w):
    """Re-read the training table through the native XLSX zip-XML records."""
    Z = zipfile.ZipFile(w)
    W = ET.fromstring(Z.read('xl/workbook.xml'))
    sid = next((v for e in W.findall('.//{*}sheet') if e.attrib['name'] == 'allcodas' for k, v in e.attrib.items() if k.endswith('}id')))
    target = next((q.attrib['Target'] for q in ET.fromstring(Z.read('xl/_rels/workbook.xml.rels')) if q.attrib['Id'] == sid))
    ss = [''.join((t.text or '' for t in item.iter() if t.tag.endswith('}t'))) for item in ET.fromstring(Z.read('xl/sharedStrings.xml'))]
    L = []
    head = None
    for _, row in ET.iterparse(Z.open(posixpath.normpath(posixpath.join('xl', target))), events=['end']):
        if not row.tag.endswith('}row'):
            continue
        z = {}
        for c in row:
            v = c.find('{*}v')
            if v is None or v.text is None:
                continue
            pp = re.match('[A-Z]+', c.attrib['r']).group()
            z[pp] = ss[int(v.text)] if c.attrib.get('t') == 's' else v.text
        row.clear()
        if head is None:
            head = {v: k for k, v in z.items()}
            continue
        if int(z[head['codaNUM2018']]) > 4930:
            break
        n = int(z[head['nClicks']])
        u = z[head['Unit']]
        if u in ('K', 'P'):
            continue
        a = tuple((float(z[head['ICI' + str(k)]]) for k in range(1, n)))
        typ = z[head['ELKI2name']].split()[-1].upper()
        if a and min(a) > 0:
            L.append((a, typ, u, int(float(z[head["Date"]]))))
    assert len(L) == 4116
    return L
