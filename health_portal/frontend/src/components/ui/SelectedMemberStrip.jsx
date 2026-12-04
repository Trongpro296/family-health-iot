import Button from './Button.jsx';
import Icon from './Icon.jsx';

export default function SelectedMemberStrip({
  member,
  onChangeMember,
  actionLabel = 'Đổi hồ sơ',
  className = '',
}) {
  if (!member || !member.id) {
    return (
      <div className={['in-selected-strip', 'is-empty', className].filter(Boolean).join(' ')}>
        <div>
          <strong>Chưa chọn thành viên gia đình</strong>
          <small>Chọn đúng hồ sơ trước khi tạo lượt theo dõi hoặc xem lịch sử.</small>
        </div>
        {onChangeMember && (
          <Button variant="outline" onClick={onChangeMember}>
            Chọn thành viên <Icon name="arrow" size={14} />
          </Button>
        )}
      </div>
    );
  }

  return (
    <div className={['in-selected-strip', className].filter(Boolean).join(' ')}>
      <div className="in-selected-strip-info">
        <span className="avatar">{member.initials || 'TV'}</span>
        <div>
          <span className="in-strip-eyebrow">Đang theo dõi</span>
          <strong className="in-wrap-anywhere">
            {member.name} ·{' '}
            <span>{member.birth && member.birth !== 'Chưa rõ' ? `Sinh ${member.birth}` : 'Chưa rõ năm sinh'}</span>
          </strong>
        </div>
      </div>
      {onChangeMember && (
        <Button variant="outline" onClick={onChangeMember}>
          {actionLabel} <Icon name="chevron" size={14} />
        </Button>
      )}
    </div>
  );
}
