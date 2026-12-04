from pathlib import Path
from copy import deepcopy
import zipfile, hashlib, json
from lxml import etree as E

ROOT = Path('D:/Project/IOT/report-work')
SRC = Path('C:/Users/Admin/Desktop/bao-cao-IoT.docx')
OUT = Path('D:/Project/IOT/bao-cao-IoT-hoan-thien-cac-chuong.docx')
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
def tag(x): return '{'+W+'}'+x
contract = (ROOT/'artifact.md').read_text(encoding='utf-8')
assert hashlib.sha256(SRC.read_bytes()).hexdigest() in contract

with zipfile.ZipFile(SRC) as src:
    original = E.fromstring(src.read('word/document.xml'))
    doc = deepcopy(original)
    body = doc.find('w:body', NS)
    paras = body.findall('w:p', NS)
    start, end = paras[121], paras[151]
    first = list(body).index(start)
    last = list(body).index(end)
    prefix = [E.tostring(x) for x in list(body)[:first]]
    suffix = [E.tostring(x) for x in list(body)[last:]]
    templates = {'CTDT-H1':paras[121], 'CTDT-H2':paras[122], 'CTDT-Text':paras[98]}

    def paragraph(text, style, chapter_index=0):
        p = E.Element(tag('p'))
        pr = deepcopy(templates[style].find('w:pPr', NS))
        p.append(pr)
        if style.startswith('CTDT-H'):
            E.SubElement(pr,tag('keepNext'))
            if style == 'CTDT-H1' and chapter_index > 0:
                E.SubElement(pr,tag('pageBreakBefore'))
        run = E.SubElement(p,tag('r'))
        textnode = E.SubElement(run,tag('t'))
        textnode.text = text
        return p

    additions=[]; chapters=0
    for line in (ROOT/'chapters.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip(): continue
        if line.startswith('# '):
            additions.append(paragraph(line[2:],'CTDT-H1',chapters));chapters+=1
        elif line.startswith('## '):
            additions.append(paragraph(line[3:],'CTDT-H2'))
        else:
            additions.append(paragraph(line,'CTDT-Text'))
    # Preserve original page break that introduces references, following added chapters.
    additions.append(deepcopy(paras[150]))
    for item in list(body)[first:last]: body.remove(item)
    for i,item in enumerate(additions): body.insert(first+i,item)
    assert [E.tostring(x) for x in list(body)[:first]] == prefix
    assert [E.tostring(x) for x in list(body)[first+len(additions):]] == suffix
    assert len(doc.findall('.//w:sectPr',NS)) == len(original.findall('.//w:sectPr',NS))
    # Keep original chapter-one headings with their following text without changing styles.
    chapter_one = False
    for p in body.findall('w:p', NS):
        st=p.find('w:pPr/w:pStyle',NS)
        value=st.get(tag('val')) if st is not None else ''
        text=''.join(p.xpath('.//w:t/text()',namespaces=NS))
        if value=='CTDT-H1':chapter_one=text=='GIỚI THIỆU ĐỀ TÀI'
        if chapter_one and value in ('CTDT-H1','CTDT-H2','CTDT-H3'):
            pr=p.find('w:pPr',NS)
            if pr.find('w:keepNext',NS) is None:E.SubElement(pr,tag('keepNext'))

    settings=E.fromstring(src.read('word/settings.xml'))
    refresh=settings.find('w:updateFields',NS)
    if refresh is None:refresh=E.SubElement(settings,tag('updateFields'))
    refresh.set(tag('val'),'true')
    with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as out:
        for info in src.infolist():
            data=src.read(info.filename)
            if info.filename=='word/document.xml':data=E.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True)
            if info.filename=='word/settings.xml':data=E.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
            out.writestr(info,data)

with zipfile.ZipFile(SRC) as src,zipfile.ZipFile(OUT) as out:
    changed=[n for n in src.namelist() if src.read(n)!=out.read(n)]
    assert set(changed)=={'word/document.xml','word/settings.xml'}, changed
    for name in ('word/styles.xml','word/numbering.xml','word/footer1.xml','word/footer2.xml'):
        if name in src.namelist():assert src.read(name)==out.read(name)
allparas=doc.findall('.//w:body/w:p',NS)
headings=[]
for p in allparas:
    st=p.find('w:pPr/w:pStyle',NS)
    if st is not None and st.get(tag('val'))=='CTDT-H1':headings.append(''.join(p.xpath('.//w:t/text()',namespaces=NS)))
assert len(headings)==6,headings
report={'output':str(OUT),'source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'changed_parts':changed,'chapter_count':6,'chapters':headings,'inserted_paragraphs':len(additions)}
(ROOT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
