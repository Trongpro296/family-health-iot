import Badge from './Badge.jsx';
import Button from './Button.jsx';
import Icon from './Icon.jsx';
import Skeleton from './Skeleton.jsx';


export default function MemberCard({
  member,
  selected = false,
  loading = false,
  duplicateName = false,
  onSelect,
  actionLabel,
  className = '',
}) {
  if (loading) {
    return (
      <article className={['in-member-card', className].filter(Boolean).join(' ')}>
        <Skeleton rows={3} label="Đang tải thẻ thành viên…" />
      </article>
    );
  }

  if (!member) return null;

  const missingConsent = member.consent_granted === false || member.consentGranted === false;
  const lastMeasured = member.date && member.date !== 'Chưa có lần đo'
    ? `${member.date}${member.time && member.time !== '—' ? ` · ${member.time}` : ''}`
    : 'Chưa có lần đo hoàn tất';

  return (
    <article
      className={['in-member-card', selected ? 'is-selected' : '', className].filter(Boolean).join(' ')}
    >
      <div className="in-member-card-head">
        <div className="person">
          <span className="avatar">{member.initials || 'TV'}</span>
          <div className="in-member-identity">
            <strong className="in-wrap-anywhere">{member.name}</strong>
            <small>
              {member.birth && member.birth !== 'Chưa rõ'
                ? `Sinh ${member.birth}`
                : 'Chưa rõ năm sinh'}
            </small>
          </div>
        </div>
        <div className="in-member-badges">
          {selected && <Badge tone="info">Đang chọn</Badge>}
          {duplicateName && <Badge tone="warning">Trùng tên</Badge>}
          {missingConsent && <Badge tone="warning">Chưa đồng ý lưu</Badge>}
        </div>
      </div>

      <div className="in-member-card-meta">
        <span>Lần đo gần nhất: {lastMeasured}</span>
      </div>

      {onSelect && (
        <div className="in-member-card-foot">
          <Button
            variant={selected ? 'dark' : 'outline'}
            full
            aria-pressed={selected}
            onClick={() => onSelect(member.id)}
          >
            {actionLabel || (selected ? 'Đang chọn để theo dõi' : 'Chọn để theo dõi')}
            <Icon name="arrow" size={15} />
          </Button>
        </div>
      )}
    </article>
  );
}
