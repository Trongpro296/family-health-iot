export default function HelpPage() {
  return (
    <div className="in-focus-stack">
      <section className="in-panel">
        <div className="panel-head"><div><h2>Hiểu đúng kết quả theo dõi</h2><p>Giải thích cách đọc bản ghi của An Tâm, không đưa ra chẩn đoán hay chỉ định điều trị.</p></div></div>
        <div className="help-grid">
          {[
            ['Nhịp mạch', 'bpm', 'Số nhịp mỗi phút ước tính từ dao động tín hiệu quang học. Chuyển động và tiếp xúc không ổn định có thể làm phép đo không đạt chất lượng.'],
            ['Độ bão hòa oxy', 'SpO₂ · %', 'Ước tính từ RED và IR; nguyên mẫu chưa được hiệu chuẩn như thiết bị y tế. Không tự điều chỉnh thuốc hoặc oxy dựa trên số này.'],
            ['Nhiệt độ bề mặt', '°C', 'Nhiệt độ vùng da hướng vào MLX90614, không phải thân nhiệt để kết luận sốt. Dùng nhiệt kế phù hợp nếu cần kiểm tra thân nhiệt.'],
            ['Dấu gạch ngang', '—', 'Thiếu dữ liệu hoặc tín hiệu chưa đủ chất lượng, không phải 0. Phiên còn dấu — không đưa vào lịch sử kết quả; vẫn có thể mở lượt để đo lại.'],
            ['Nhiệt chưa ổn định', 'Trung vị', 'Có thể hiện trung vị từ các mẫu nhiệt đã đọc kèm số mẫu và cảnh báo. Có số không có nghĩa phép đo đã vượt kiểm tra ổn định.'],
            ['Biểu đồ tín hiệu', 'IR / RED', 'Đã lọc giúp xem dao động nhịp; Tín hiệu gốc giữ mức nền. Đổi cách vẽ không làm thay đổi dữ liệu gốc hoặc chỉ số đã lưu.'],
          ].map(([title, unit, text]) => <article key={title}><span className="help-unit">{unit}</span><h3>{title}</h3><p>{text}</p></article>)}
        </div>
      </section>
      <section className="in-panel"><div className="panel-head"><h2>Chuẩn bị một lần đo</h2></div><div className="in-showcase-pad">
        <ol><li>Chọn đúng thành viên và kiểm tra mã HS trước khi tạo lượt.</li><li>Đặt thiết bị chắc trên mặt phẳng, cố định ngón tay trên MAX30102; hướng cảm biến nhiệt vào vùng da cần đo.</li><li>Khi thiết bị yêu cầu, dùng tay còn lại bấm ngắn nút rời GPIO33. Giữ yên trong lúc kiểm tra tiếp xúc và thu mẫu khoảng 15 giây.</li><li>Chỉ nhấc tay khi hướng dẫn báo đã thu xong. Chờ lưu và phân tích; nếu thiếu chỉ số, chỉnh tư thế rồi đo lại.</li></ol>
        <p>An Tâm phục vụ ghi nhận và theo dõi sức khỏe gia đình. Không dùng số đo nguyên mẫu để tự chẩn đoán, kê thuốc hoặc thay thế việc thăm khám. Nếu cảm thấy không khỏe, hãy liên hệ nhân viên y tế; không trì hoãn hỗ trợ để chờ thiết bị đo được.</p>
      </div></section>
    </div>
  );
}
