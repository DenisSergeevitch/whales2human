"""Reads an .xlsx with the standard library only: {sheet: [row dicts]}."""
import zipfile,re,xml.etree.ElementTree as E
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def read(p):
    z=zipfile.ZipFile(p);S=[''.join(t.text or '' for t in s.iter(N+'t')) for s in E.fromstring(z.read('xl/sharedStrings.xml'))]
    R={r.get('Id'):r.get('Target') for r in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))};o={}
    for s in E.fromstring(z.read('xl/workbook.xml')).iter(N+'sheet'):
        t=R[s.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')];rows=[]
        for r in E.fromstring(z.read('xl/'+t.lstrip('/').removeprefix('xl/'))).iter(N+'row'):
            d={}
            for c in r.iter(N+'c'):
                v=c.find(N+'v');k=re.match('[A-Z]+',c.get('r'))[0];i=c.find(N+'is')
                d[k]=''.join(q.text or '' for q in i.iter(N+'t')) if i is not None else None if v is None else S[int(v.text)] if c.get('t')=='s' else v.text
            rows.append(d)
        h=rows[0] if rows else {};o[s.get('name')]=[{h.get(k) or k:v for k,v in d.items()} for d in rows[1:]]
    return o
if __name__=='__main__':
    for k,v in read('../../cache/array/det.xlsx').items():
        print('##',k,len(v))
        for r in v[:3 if len(v)>40 else 14]: print('  ',str(r)[:900])
