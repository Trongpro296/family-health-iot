from pathlib import Path
from copy import deepcopy
import zipfile, hashlib, json, re
from lxml import etree as E

ROOT=Path('D:/Project/IOT/report-work/update-2026-11-02')
SRC=Path('C:/Users/Admin/Desktop/bao-cao-IoT.docx')
OUT=Path('D:/Project/IOT/bao-cao-IoT-cap-nhat-code-02-11-2026.docx')
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
NS={'w':W}
def tag(n):return '{'+W+'}'+n

def read_log(path):
    data=path.read_bytes()
    return data.decode('utf-16' if data.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
unit=read_log(ROOT/'unit-tests.log')
ui=read_log(ROOT/'ui-test.log')
assert 'Ran 25 tests' in unit and 'OK' in unit
assert 'UI passed: 3 research metrics, 3 tabs, visible demo and clinical limits' in ui
content=(ROOT/'chapters.txt').read_text(encoding='utf-8')
content=content.replace('[UNIT_TEST_SUMMARY]', 'Ngày 02/11/2026, lệnh unittest discover chạy 25 kiểm thử và tất cả đều đạt. Bộ kiểm thử gồm hai ca cấu hình cloud, ba ca cấu hình kết nối, ba ca hợp đồng firmware–Collector, tám ca pipeline và chín ca physiology. Các kết quả được ghi nhận tại commit 2d28146; kiểm thử tự động không kết nối phần cứng hoặc dịch vụ dữ liệu thật.')
content=content.replace('[UI_TEST_SUMMARY]', 'Script tests/test_ui.py được chạy riêng và đạt: dashboard khởi tạo không có exception, có ba thẻ đúng tên, nhịp mạch và nhiệt độ có giá trị trong nguồn Minh họa, ba tab đúng thứ tự, có banner dữ liệu mô phỏng và dòng chưa có kết luận y khoa. Ca này không xác nhận mọi nhánh giao diện với MongoDB hoặc hành vi tương tác trên mọi thiết bị.')
content=content.replace('[CONCLUSION_TEST_SUMMARY]', 'Bộ 25 kiểm thử tự động và script kiểm tra giao diện được chạy lại đều đạt trong môi trường phần mềm đã thiết lập.')
assert not re.search(r'\[(UNIT|UI|CONCLUSION)_TEST_SUMMARY\]',content)
(ROOT/'chapters-final.txt').write_text(content,encoding='utf-8')
replacements=json.loads((ROOT/'chapter_one_replacements.json').read_text(encoding='utf-8'))

links={
'tài liệu MAX30102 của Analog Devices':'https://www.analog.com/media/en/technical-documentation/data-sheets/MAX30102.pdf',
'hướng dẫn SpO₂ của Analog Devices':'https://www.analog.com/en/resources/technical-articles/2022/07/16/12/29/guidelines-for-spo2-measurement--maxim-integrated.html',
'mã MAX30102_by_RF':'https://github.com/aromring/MAX30102_by_RF/blob/master/algorithm_by_RF.cpp',
'mã tham khảo MAX30102_by_RF':'https://github.com/aromring/MAX30102_by_RF/blob/master/algorithm_by_RF.cpp',
'tài liệu Melexis':'https://www.melexis.com/-/media/files/documents/datasheets/mlx90614-datasheet-melexis.pdf',
'đặc tả I2C của NXP':'https://www.nxp.com/docs/en/user-guide/UM10204.pdf',
'Đặc tả MQTT 3.1.1':'https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html',
'AHA':'https://www.heart.org/en/health-topics/high-blood-pressure/the-facts-about-high-blood-pressure/all-about-heart-rate-pulse',
'RCP NEWS2 (2017)':'https://www.rcp.ac.uk/media/a4ibkkbf/news2-final-report_0_0.pdf',
'NHS England (2022)':'https://www.england.nhs.uk/coronavirus/wp-content/uploads/sites/52/2020/12/C1634-suspected-Coronavirus-important-information-to-keep-you-safe-at-home-V8_210422.pdf',
}

with zipfile.ZipFile(SRC) as src:
    original=E.fromstring(src.read('word/document.xml'))
    doc=deepcopy(original);body=doc.find('w:body',NS);paras=body.findall('w:p',NS)
    start,end=paras[121],paras[151];first=list(body).index(start);last=list(body).index(end)
    front=[E.tostring(x) for x in list(body)[:list(body).index(paras[96])]]
    tail=[E.tostring(x) for x in list(body)[last:]]
    templates={'CTDT-H1':paras[121],'CTDT-H2':paras[122],'CTDT-Text':paras[98]}
    rels=E.fromstring(src.read('word/_rels/document.xml.rels'))
    ids={x.get('Id') for x in rels};link_ids={}
    existing_styles=E.fromstring(src.read('word/styles.xml'))
    hyperlink_style=any(x.get(tag('styleId'))=='Hyperlink' for x in existing_styles)
    for label,url in links.items():
        if url not in link_ids:
            i=1
            while f'rIdReport{i}' in ids:i+=1
            rid=f'rIdReport{i}';ids.add(rid);link_ids[url]=rid
            E.SubElement(rels,'{'+P+'}Relationship',Id=rid,Type=R+'/hyperlink',Target=url,TargetMode='External')

    def add_text(parent,text,hyperlink=False):
        if not text:return
        run=E.SubElement(parent,tag('r'))
        if hyperlink and hyperlink_style:
            pr=E.SubElement(run,tag('rPr'));E.SubElement(pr,tag('rStyle')).set(tag('val'),'Hyperlink')
        node=E.SubElement(run,tag('t'));node.set('{http://www.w3.org/XML/1998/namespace}space','preserve');node.text=text

    def write_text(p,text,use_links=True):
        if not use_links:add_text(p,text);return
        remaining=text
        while remaining:
            found=[(remaining.find(label),label,url) for label,url in links.items() if label in remaining]
            if not found:add_text(p,remaining);break
            at,label,url=min(found,key=lambda x:(x[0],-len(x[1])))
            add_text(p,remaining[:at]);h=E.SubElement(p,tag('hyperlink'));h.set('{'+R+'}id',link_ids[url]);add_text(h,label,True)
            remaining=remaining[at+len(label):]

    def paragraph(text,style,chapter=0):
        p=E.Element(tag('p'));pr=deepcopy(templates[style].find('w:pPr',NS));p.append(pr)
        if style.startswith('CTDT-H'):
            E.SubElement(pr,tag('keepNext'))
            if style=='CTDT-H1' and chapter>0:E.SubElement(pr,tag('pageBreakBefore'))
        write_text(p,text,style=='CTDT-Text');return p

    additions=[];count=0
    for line in content.splitlines():
        if not line.strip():continue
        if line.startswith('# '):additions.append(paragraph(line[2:],'CTDT-H1',count));count+=1
        elif line.startswith('## '):additions.append(paragraph(line[3:],'CTDT-H2'))
        else:additions.append(paragraph(line,'CTDT-Text'))
    additions.append(deepcopy(paras[150]))
    for x in list(body)[first:last]:body.remove(x)
    for i,x in enumerate(additions):body.insert(first+i,x)
    applied=[];chapter_one=False
    for p in body.findall('w:p',NS):
        st=p.find('w:pPr/w:pStyle',NS);style=st.get(tag('val')) if st is not None else ''
        text=''.join(p.xpath('.//w:t/text()',namespaces=NS))
        if style=='CTDT-H1':chapter_one=text=='GIỚI THIỆU ĐỀ TÀI'
        if not chapter_one:continue
        if style in ('CTDT-H1','CTDT-H2','CTDT-H3'):
            pr=p.find('w:pPr',NS)
            if pr.find('w:keepNext',NS) is None:E.SubElement(pr,tag('keepNext'))
        if text in replacements:
            for x in list(p):
                if x.tag!=tag('pPr'):p.remove(x)
            write_text(p,replacements[text],False);applied.append(text)
    assert len(applied)==len(replacements),(len(applied),len(replacements))
    assert [E.tostring(x) for x in list(body)[:len(front)]]==front
    assert [E.tostring(x) for x in list(body)[first+len(additions):]]==tail
    assert [E.tostring(x) for x in original.findall('.//w:sectPr',NS)]==[E.tostring(x) for x in doc.findall('.//w:sectPr',NS)]
    text=' '.join(doc.xpath('//w:t/text()',namespaces=NS))
    assert 'Đề tài không thực hiện tính BPM' not in text
    assert 'chưa tính BPM hoặc SpO₂' not in text
    assert '[UNIT_TEST_SUMMARY]' not in text
    settings=E.fromstring(src.read('word/settings.xml'));refresh=settings.find('w:updateFields',NS)
    if refresh is None:refresh=E.SubElement(settings,tag('updateFields'))
    refresh.set(tag('val'),'true')
    patches={'word/document.xml':doc,'word/settings.xml':settings,'word/_rels/document.xml.rels':rels}
    with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as out:
        for info in src.infolist():
            data=E.tostring(patches[info.filename],xml_declaration=True,encoding='UTF-8',standalone=True) if info.filename in patches else src.read(info.filename)
            out.writestr(info,data)

with zipfile.ZipFile(SRC) as src,zipfile.ZipFile(OUT) as out:
    changed=[n for n in src.namelist() if src.read(n)!=out.read(n)]
    assert set(changed)==set(patches)
    assert out.testzip() is None
report={'output':str(OUT),'reference':str(SRC),'reference_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'commit':'2d28146','date':'2026-11-02','tests_passed':25,'ui_test_passed':True,'changed_parts':changed,'styles_unchanged':True,'chapter_one_paragraphs_updated':len(applied)}
(ROOT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
