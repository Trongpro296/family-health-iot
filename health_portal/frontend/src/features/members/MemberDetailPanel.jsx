import { Badge, Button, EmptyState, Icon } from '../../components/ui/index.js';

export default function MemberDetailPanel({
  member,
  duplicateName = false,
  onEdit,
  onStartTracking,
  onOpenHistory,
  onClearSelection,
}) {
  if (!member) {
    return (
      <section className="in-panel" aria-label="Chi tiết hồ sơ đang chọn">
        <EmptyState
          icon="users"
          title="Chưa chọn thành viên gia đình"
          description="Chọn thành viên trong danh sách."
        />
      </section>
    );
  }

  return (
    <section className="in-panel in-member-detail" aria-label="Chi tiết hồ sơ đang chọn">
      <div className="panel-head">
        <div>
          <h2 className="in-wrap-anywhere">{member.name}</h2>
          <p>{member.birthLabel}</p>
        </div>
        <span className="avatar large">{member.initials}</span>
      </div>

      <div className="in-showcase-pad in-showcase-stack">
        <div className="in-showcase-row">
          <Badge tone={member.consent_granted ? 'techOk' : 'warning'}>
            {member.consent_granted ? 'Đã đồng ý lưu hồ sơ' : 'Chưa đồng ý lưu'}
          </Badge>
          {duplicateName && <Badge tone="warning">Trùng tên trong danh sách</Badge>}
        </div>

        {!member.consent_granted && (
          <p className="fine-print in-field-error" role="status">
            Cần đồng ý lưu hồ sơ để bắt đầu đo.
          </p>
        )}

        <div className="in-showcase-row">
          <Button variant="outline" onClick={() => onEdit?.(member)}>
            Chỉnh sửa hồ sơ
          </Button>
          <Button
            variant="dark"
            disabled={!member.consent_granted}
            onClick={() => onStartTracking?.(member.id)}
          >
            Mở lần theo dõi <Icon name="arrow" size={15} />
          </Button>
          <Button variant="outline" onClick={() => onOpenHistory?.(member.id)}>
            Xem lịch sử
          </Button>
          {onClearSelection && (
            <Button variant="text" onClick={() => onClearSelection()}>
              Bỏ chọn
            </Button>
          )}
        </div>
      </div>
    </section>
  );
}
