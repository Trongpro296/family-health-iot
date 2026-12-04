import { useState } from 'react';
import {
  Badge,
  Button,
  DetailsPanel,
  Dialog,
  EmptyState,
  ErrorBanner,
  Field,
  MemberCard,
  MetricCard,
  Pagination,
  SelectedMemberStrip,
  Skeleton,
} from '../../components/ui/index.js';

const DEMO_CARDS = [
  {
    id: 'pat_1985_an_01',
    name: 'Nguyễn Minh An',
    birth: '1985',
    initials: 'MA',
    date: '03/12/2026',
    time: '08:30',
    consent_granted: true,
  },
  {
    id: 'pat_1998_an_02',
    name: 'Nguyễn Minh An',
    birth: '1998',
    initials: 'MA',
    date: 'Chưa có lần đo',
    time: '—',
    consent_granted: true,
  },
  {
    id: 'pat_long_name_03',
    name: 'Nguyễn Trần Phương Thảo Minh Ngọc Khánh Linh',
    birth: '',
    initials: 'KL',
    date: 'Chưa có lần đo',
    time: '—',
    consent_granted: false,
  },
];

export default function ComponentsShowcase() {
  const [selectedId, setSelectedId] = useState(DEMO_CARDS[0].id);
  const [page, setPage] = useState(1);
  const [sampleField, setSampleField] = useState('');
  const [showError, setShowError] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);

  const selectedMember = DEMO_CARDS.find((m) => m.id === selectedId) || DEMO_CARDS[0];

  return (
    <div className="in-showcase-stack">
      <section className="in-panel in-showcase-section">
        <div className="panel-head">
          <div>
            <h2>SelectedMemberStrip</h2>
            <p>Luôn hiển thị tên, thông tin sinh và mã hồ sơ rõ ràng khi đổi thành viên.</p>
          </div>
          <Badge tone="info">R06 UI Kit</Badge>
        </div>
        <div className="in-showcase-pad">
          <SelectedMemberStrip
            member={selectedMember}
            onChangeMember={() =>
              setSelectedId((prev) =>
                prev === DEMO_CARDS[0].id ? DEMO_CARDS[1].id : DEMO_CARDS[0].id,
              )
            }
          />
          <SelectedMemberStrip member={null} />
        </div>
      </section>

      <section className="in-panel in-showcase-section">
        <div className="panel-head">
          <div>
            <h2>MemberCard (trùng tên, tên dài, thiếu năm sinh/đồng ý, đang tải)</h2>
            <p>Không tràn ngang ở 390px và phân biệt hai hồ sơ trùng tên bằng mã hồ sơ.</p>
          </div>
        </div>
        <div className="in-member-card-grid in-showcase-pad">
          {DEMO_CARDS.map((card, index) => (
            <MemberCard
              key={card.id}
              member={card}
              selected={selectedId === card.id}
              duplicateName={index < 2}
              onSelect={setSelectedId}
            />
          ))}
          <MemberCard loading />
        </div>
      </section>

      <section className="in-panel in-showcase-section">
        <div className="panel-head">
          <div>
            <h2>MetricCard & DetailsPanel</h2>
            <p>Hiển thị số kỹ thuật hoặc dấu — khi thiếu chất lượng; không tự kết luận y tế.</p>
          </div>
        </div>
        <div className="in-showcase-pad">
          <div className="in-metric-card-grid">
            <MetricCard metricKey="bpm" reading={{ value: 80, technical_valid: true }} />
            <MetricCard metricKey="spo2" reading={{ value: null, technical_valid: false }} />
            <MetricCard
              metricKey="surface_temperature"
              reading={{ value: null, technical_valid: false }}
              observedTemp={{ value: 35.55, count: 15, stable: false }}
            />
            <MetricCard metricKey="bpm" status="loading" />
            <MetricCard
              metricKey="spo2"
              status="error"
              errorMessage="Chưa đọc được bản ghi kết quả."
              onRetry={() => {}}
            />
          </div>
          <DetailsPanel summary="Chi tiết kỹ thuật & waveform (đóng mặc định)">
            <p className="fine-print">
              Khối chi tiết chỉ tải dữ liệu waveform khi người dùng chủ động mở trên màn hình kết quả (R12).
            </p>
          </DetailsPanel>
        </div>
      </section>

      <section className="in-panel in-showcase-section">
        <div className="panel-head">
          <div>
            <h2>Button, Badge, Field, Dialog & Feedback</h2>
            <p>Vùng chạm tối thiểu 44×44px, focus ring rõ và giữ nguyên reduced-motion.</p>
          </div>
        </div>
        <div className="in-showcase-pad in-showcase-stack">
          <div className="in-showcase-row">
            <Button variant="dark">Nút chính</Button>
            <Button variant="outline">Nút phụ</Button>
            <Button variant="danger">Nút cảnh báo</Button>
            <Button variant="dark" loading loadingLabel="Đang gửi…">
              Gửi
            </Button>
            <Button variant="outline" onClick={() => setDialogOpen(true)}>
              Mở Dialog mẫu
            </Button>
          </div>
          <div className="in-showcase-row">
            <Badge tone="neutral">Trung tính</Badge>
            <Badge tone="info">Đang chọn</Badge>
            <Badge tone="warning">Cảnh báo nhẹ</Badge>
            <Badge tone="error">Lỗi xác thực</Badge>
            <Badge tone="techOk">Hoàn tất kỹ thuật</Badge>
          </div>
          <div className="in-showcase-fields">
            <Field
              label="Ghi chú mẫu"
              optional
              hint="Tối đa 1000 ký tự."
              error={showError ? 'Ví dụ lỗi gắn aria-describedby và role=alert.' : ''}
              renderControl={(props) => (
                <input
                  {...props}
                  value={sampleField}
                  onChange={(e) => setSampleField(e.target.value)}
                  placeholder="Nhập ghi chú…"
                />
              )}
            />
            <Button variant="outline" onClick={() => setShowError((prev) => !prev)}>
              {showError ? 'Ẩn lỗi mẫu' : 'Hiện lỗi mẫu'}
            </Button>
          </div>
          <ErrorBanner
            message="Ví dụ ErrorBanner tách biệt lỗi mạng với hết hạn phiên."
            onRetry={() => {}}
          />
          <EmptyState
            icon="pulse"
            title="Chưa có phiên đo"
            description="Trạng thái rỗng rõ ràng, không chèn số liệu mẫu khi đã đăng nhập."
            actionLabel="Lần theo dõi mới"
            onAction={() => {}}
          />
          <Skeleton rows={3} />
        </div>
        <Pagination page={page} pageSize={5} total={12} onPageChange={setPage} />
      </section>

      <Dialog
        open={dialogOpen}
        title="Hộp thoại xác nhận mẫu"
        onClose={() => setDialogOpen(false)}
      >
        <div className="dialog-copy">
          <p>
            Hộp thoại khóa Tab vòng kín bên trong, nhấn Escape để đóng và trả focus đúng về nút vừa mở.
          </p>
          <div className="in-showcase-row">
            <Button variant="outline" onClick={() => setDialogOpen(false)}>
              Đóng
            </Button>
            <Button variant="dark" onClick={() => setDialogOpen(false)}>
              Xác nhận
            </Button>
          </div>
        </div>
      </Dialog>
    </div>
  );
}
