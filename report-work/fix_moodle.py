import zipfile, shutil, os, xml.etree.ElementTree as ET

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
ET.register_namespace('w', W)

def tag(x):
    return '{' + W + '}' + x

def make_para(text, style='CTDT-Text'):
    p = ET.Element(tag('p'))
    pPr = ET.SubElement(p, tag('pPr'))
    pStyle = ET.SubElement(pPr, tag('pStyle'))
    pStyle.set(tag('val'), style)
    if style == 'CTDT-Text':
        spacing = ET.SubElement(pPr, tag('spacing'))
        spacing.set(tag('line'), '288')
        spacing.set(tag('lineRule'), 'auto')
    r = ET.SubElement(p, tag('r'))
    t = ET.SubElement(r, tag('t'))
    t.text = text
    return p

mo_dau_texts = [
    "Trong những năm gần đây, sự phát triển mạnh mẽ của công nghệ Internet vạn vật (Internet of Things – IoT) cùng các kỹ thuật xử lý tín hiệu số đã mở ra nhiều hướng tiếp cận mới trong lĩnh vực y tế thông minh và chăm sóc sức khỏe từ xa (Telehealth / Remote Patient Monitoring). Đặc biệt, đối với người cao tuổi, người có bệnh lý tim mạch mãn tính hoặc người sống độc lập, việc theo dõi định kỳ các chỉ số sinh hiệu như nhịp tim, độ bão hòa oxy trong máu (SpO₂) và thân nhiệt bề mặt, kết hợp với khả năng tự động phát hiện các sự cố nguy hiểm như té ngã và cảnh báo khẩn cấp (SOS), đóng vai trò hết sức quan trọng nhằm hỗ trợ kịp thời và giảm thiểu rủi ro biến chứng nguy hiểm đến tính mạng.",
    "Tuy nhiên, trong các hệ thống IoT giám sát sức khỏe phân tán, các thách thức kỹ thuật lớn thường nảy sinh từ tính chất bất định của đường truyền mạng Internet không dây (sự cố mất mạng Wi-Fi, trễ mạng, mất gói tin) và giới hạn tài nguyên phần cứng tại thiết bị biên. Nếu hệ thống truyền dữ liệu thiếu cơ chế kiểm soát biên nhận, các phiên đo có thể bị mất mát, tạo bản ghi trùng lặp hoặc khiến dữ liệu hiển thị trên giao diện giám sát không phản ánh đúng trạng thái thực tế của thiết bị. Bên cạnh đó, việc nhận diện té ngã bằng cảm biến chuyển động thường dễ bị báo động giả nếu chỉ dựa trên một ngưỡng gia tốc va chạm đơn lẻ mà không có chuỗi kiểm tra chuyển động và khoảng thời gian đệm cho phép người dùng xác nhận hay hủy bỏ.",
    "Xuất phát từ những yêu cầu thực tiễn đó, đề tài \"Hệ thống IoT thu thập và phân tích tín hiệu\" (với tên gọi Signal Lab) được nhóm thực hiện nhằm xây dựng một giải pháp toàn diện từ thiết bị biên đến đám mây. Hệ thống tích hợp vi điều khiển ESP32 cùng các cảm biến MAX30102, GY-906 và MPU để thu thập tín hiệu theo từng phiên đo độc lập, lưu trữ bền vững tại chỗ qua hệ thống tệp LittleFS/NVS, truyền thông bảo mật qua giao thức MQTT mã hóa TLS, lưu trữ đĩa bền vững trên MongoDB và trực quan hóa phân tích thông qua giao diện Web Streamlit. Hệ thống đồng thời tích hợp thuật toán phát hiện nghi ngã 4 pha theo cửa sổ thời gian, nút bấm cứu hộ SOS khẩn cấp và tiến trình quét nền tự động nhắc nhở lịch đo định kỳ hai chiều.",
    "Báo cáo bài tập lớn được tổ chức thành 6 chương với các nội dung chính như sau:",
    "- Chương 1. Giới thiệu đề tài: Trình bày bối cảnh đặt vấn đề, mục tiêu, phạm vi nghiên cứu và phương pháp thực hiện đề tài.",
    "- Chương 2. Cơ sở lý thuyết: Tổng quan cơ sở lý thuyết về tín hiệu quang thể tích đồ (PPG), cảm biến nhịp tim/SpO₂ MAX30102, cảm biến nhiệt độ hồng ngoại GY-906/MLX90614, cảm biến quán tính MPU, các giao tiếp I2C, MQTT-TLS, cơ chế xác nhận tầng ứng dụng, cơ sở dữ liệu MongoDB Time-Series, lưu trữ cục bộ LittleFS/NVS và kỹ thuật tiền xử lý dữ liệu.",
    "- Chương 3. Phân tích và thiết kế hệ thống: Phân tích các yêu cầu chức năng, phi chức năng, thiết kế kiến trúc tổng thể 5 tầng, sơ đồ kết nối phần cứng, vòng đời phiên đo, thuật toán nhận diện nghi ngã 4 pha, thiết kế giao thức dữ liệu theo topic, thiết kế lịch đo và mô hình dữ liệu trong MongoDB.",
    "- Chương 4. Hiện thực hệ thống: Chi tiết cài đặt firmware trên ESP32, cấu hình broker MQTT, bộ thu thập dữ liệu Collector trên nền Python, tiến trình chạy nền quét lịch hẹn đo, thuật toán phân tích nhịp mạch và SpO₂, cùng giao diện Web Dashboard 4 tab trên Streamlit.",
    "- Chương 5. Kiểm thử và đánh giá: Trình bày môi trường và kết quả 52 kịch bản kiểm thử tự động, 13 ca kiểm thử tích hợp MQTT, các thử nghiệm thực tế trên mô hình phần cứng và trên người thật, đánh giá tính toàn vẹn dữ liệu và thảo luận các mặt hạn chế của mô hình.",
    "- Chương 6. Kết luận và hướng phát triển: Tổng kết các kết quả đạt được của hệ thống và đề xuất các hướng nghiên cứu, hoàn thiện tiếp theo."
]

refs_texts = [
    "Analog Devices, \"MAX30102: High-Sensitivity Pulse Oximeter and Heart-Rate Sensor for Wearable Health,\" Datasheet, Rev. 1, 2018.",
    "Melexis, \"MLX90614: Single and Dual Zone Infra Red Thermometer in TO-39,\" Datasheet, Rev. 012, 2019.",
    "InvenSense, \"MPU-6000 and MPU-6050 Product Specification,\" Revision 3.4, 2013.",
    "OASIS Standard, \"MQTT Version 3.1.1,\" OASIS Standard, 2014.",
    "MongoDB Inc., \"MongoDB Documentation: Time Series Collections,\" https://www.mongodb.com/docs/manual/core/timeseries-collections/, truy cập năm 2026.",
    "Espressif Systems, \"ESP32 Technical Reference Manual,\" Version 5.1, 2024.",
    "J. G. Webster, \"Medical Instrumentation: Application and Design,\" 4th ed., John Wiley & Sons, 2009.",
    "J. Allen, \"Photoplethysmography and its application in clinical physiological measurement,\" Physiological Measurement, vol. 28, no. 3, pp. R1–R39, 2007.",
    "Streamlit Inc., \"Streamlit Documentation,\" https://docs.streamlit.io, truy cập năm 2026."
]

def process_doc(src_path, dst_path):
    print(f"Reading from: {src_path}")
    with zipfile.ZipFile(src_path, 'r') as zin:
        tree = ET.fromstring(zin.read('word/document.xml'))
        namespaces = {'w': W}
        body = tree.find('w:body', namespaces)
        all_children = list(body)
        
        # We need to find the REAL MỞ ĐẦU (style CTDT-H0) and REAL CHƯƠNG 1 (style CTDT-H1)
        mo_dau_idx = -1
        chuong1_idx = -1
        ref_heading_idx = -1
        
        for i, elem in enumerate(all_children):
            txt = ''.join([t.text for t in elem.findall('.//w:t', namespaces) if t.text]).strip()
            st = elem.find('.//w:pStyle', namespaces)
            st_val = st.attrib.get(tag('val')) if st is not None else ''
            
            # Real MỞ ĐẦU has style CTDT-H0
            if txt == 'MỞ ĐẦU' and st_val == 'CTDT-H0':
                mo_dau_idx = i
            # Real GIỚI THIỆU ĐỀ TÀI has style CTDT-H1
            elif 'GIỚI THIỆU ĐỀ TÀI' in txt and st_val == 'CTDT-H1':
                chuong1_idx = i
            elif 'TÀI LIỆU THAM KHẢO' in txt and st_val == 'CTDT-H0':
                ref_heading_idx = i
                
        print(f"Indices found: mo_dau={mo_dau_idx}, chuong1={chuong1_idx}, ref={ref_heading_idx}")
        assert mo_dau_idx != -1 and chuong1_idx != -1 and ref_heading_idx != -1
        assert mo_dau_idx < chuong1_idx < ref_heading_idx
        
        # Remove old paragraphs between MỞ ĐẦU and CHƯƠNG 1
        for elem in all_children[mo_dau_idx + 1 : chuong1_idx]:
            body.remove(elem)
            
        insert_pos = mo_dau_idx + 1
        for t in mo_dau_texts:
            new_p = make_para(t, 'CTDT-Text')
            body.insert(insert_pos, new_p)
            insert_pos += 1
            
        # Re-find ref_heading_idx in current body
        all_children = list(body)
        for i, elem in enumerate(all_children):
            txt = ''.join([t.text for t in elem.findall('.//w:t', namespaces) if t.text]).strip()
            st = elem.find('.//w:pStyle', namespaces)
            st_val = st.attrib.get(tag('val')) if st is not None else ''
            if 'TÀI LIỆU THAM KHẢO' in txt and st_val == 'CTDT-H0':
                ref_heading_idx = i
                break
                
        # Remove old ref elements after TÀI LIỆU THAM KHẢO
        for elem in all_children[ref_heading_idx + 1 : ]:
            txt = ''.join([t.text for t in elem.findall('.//w:t', namespaces) if t.text]).strip()
            if 'Moodle' in txt or not txt:
                body.remove(elem)
                
        insert_pos = ref_heading_idx + 1
        for t in refs_texts:
            new_p = make_para(t, 'CTDT-NumerRef')
            body.insert(insert_pos, new_p)
            insert_pos += 1
            
        with zipfile.ZipFile(dst_path, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == 'word/document.xml':
                    zout.writestr(item, ET.tostring(tree, encoding='utf-8'))
                else:
                    zout.writestr(item, zin.read(item.filename))
                    
        print(f"SUCCESS written to: {dst_path}")

if __name__ == '__main__':
    src = r"D:\Project\IOT\bao-cao-IoT-bo-sung-tu-viet-tat-va-cong-thuc-10-11-2026.docx.bak"
    dst = r"D:\Project\IOT\bao-cao-IoT-hoan-chinh-final-10-11-2026.docx"
    process_doc(src, dst)
