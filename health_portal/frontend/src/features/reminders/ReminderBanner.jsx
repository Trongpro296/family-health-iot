import { useRef, useState } from 'react';
import { Button, Icon } from '../../components/ui/index.js';

export default function ReminderBanner({
  dueMembers = [],
  api,
  hidden = false,
  onOpenMeasurement,
  onActionDone,
  onNotify,
}) {
  const [busyMemberId, setBusyMemberId] = useState('');
  const actionLock = useRef(false);

  if (hidden || !Array.isArray(dueMembers) || dueMembers.length === 0) {
    return null;
  }

  async function handleAction(member, action, openMeasurement = false) {
    if (!api || !member?.id || actionLock.current) return;
    actionLock.current = true;
    setBusyMemberId(member.id);
    try {
      const res = await api.family.postReminderAction(member.id, { action });
      await onActionDone?.(res?.patient, member.id, action);
      if (openMeasurement) {
        onOpenMeasurement?.(member.id);
      } else onNotify?.(
        action === 'snooze'
          ? `Đã hoãn nhắc ${member.name} thêm 15 phút.`
          : `Đã bỏ nhắc hôm nay cho ${member.name}.`,
      );
    } catch (err) {
      onNotify?.(err?.message || 'Chưa cập nhật được trạng thái lời nhắc.');
    } finally {
      actionLock.current = false;
      setBusyMemberId('');
    }
  }

  return (
    <aside className="in-reminder-banner" aria-label="Lịch nhắc đo đến giờ">
      <div className="in-reminder-banner-head">
        <span className="in-reminder-icon" aria-hidden="true">
          <Icon name="clock" size={18} />
        </span>
        <div>
          <strong>
            Đến giờ theo dõi định kỳ: {dueMembers.map((m) => m.name).join(', ')}
          </strong>
        </div>
      </div>

      <div className="in-reminder-list">
        {dueMembers.map((m) => {
          const isBusy = busyMemberId === m.id;
          return (
            <div key={m.id} className="in-reminder-item">
              <div className="in-reminder-member">
                <strong>{m.name}</strong>
                <span>
                  Hẹn {m.reminder?.time} (UTC+7)
                </span>
              </div>
              <div className="in-reminder-actions">
                <Button
                  variant="dark"
                  onClick={() => void handleAction(m, 'done', true)}
                  disabled={isBusy}
                >
                  Mở đo
                </Button>
                <Button
                  variant="outline"
                  onClick={() => void handleAction(m, 'snooze')}
                  loading={isBusy}
                  disabled={isBusy}
                >
                  Để sau 15 phút
                </Button>
                <Button
                  variant="text"
                  onClick={() => void handleAction(m, 'done')}
                  disabled={isBusy}
                >
                  Bỏ nhắc hôm nay
                </Button>
              </div>
            </div>
          );
        })}
      </div>
    </aside>
  );
}
