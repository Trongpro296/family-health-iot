import { useEffect, useRef, useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { queryKeys } from '../../app/queryClient.js';
import { useOptionalSession } from '../../hooks/useSession.js';
import { Badge, Button, Dialog, ErrorBanner, Skeleton } from '../../components/ui/index.js';

const LABELS = { unlinked: 'Chưa kết nối', pending: 'Chờ mở Telegram', confirming: 'Chờ xác nhận trong Telegram', linked: 'Đã kết nối', expired: 'Liên kết đã hết hạn', not_configured: 'Chưa cấu hình bot' };

export default function TelegramConnection({ member, api, sessionGeneration = 1, initialLink = null, inline = false }) {
  const session = useOptionalSession();
  const queryClient = useQueryClient();
  const [link, setLink] = useState(initialLink);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [confirmDisconnect, setConfirmDisconnect] = useState(false);
  const lock = useRef(false);
  const alive = useRef(true);
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);
  const key = [...queryKeys.memberScope(session?.sessionGeneration ?? sessionGeneration, session?.siteId || '', member.id), 'telegram'];
  const query = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => api.family.getTelegramStatus(member.id, { signal }),
    enabled: Boolean(api?.family?.getTelegramStatus),
    refetchInterval: (q) => ['pending', 'confirming'].includes(q.state.data?.telegram?.state) ? 3000 : false,
    refetchIntervalInBackground: false,
    staleTime: 0,
    initialData: initialLink ? { telegram: initialLink } : undefined,
  });
  const status = query.data?.telegram;
  const linked = status?.state === 'linked';
  const pending = ['pending', 'confirming'].includes(status?.state);
  const expired = status?.state === 'expired';
  const safeUrl = !expired && !status?.demo && /^https:\/\/t\.me\/[a-zA-Z0-9_]+\?start=[a-zA-Z0-9_-]{32}$/.test(link?.url || '') ? link.url : '';

  async function act(action) {
    if (lock.current) return;
    lock.current = true;
    setBusy(action); setError(''); setNotice('');
    try {
      await queryClient.cancelQueries({ queryKey: key });
      let result;
      if (action === 'create') result = await api.family.createTelegramLink(member.id);
      else if (action === 'disconnect') result = await api.family.unlinkTelegram(member.id, status?.connection_version);
      else if (action === 'confirmDemo') result = await api.family.confirmDemoTelegram(member.id);
      else result = await api.family.testTelegram(member.id, status?.connection_version);
      if (!alive.current) return;
      queryClient.setQueryData(key, result);
      if (action === 'create') setLink(result.telegram);
      if (action === 'disconnect') { setLink(null); setConfirmDisconnect(false); }
      if (action === 'test') setNotice(result.telegram?.demo ? 'Đã mô phỏng tin thử; không gửi Telegram thật.' : 'Đã gửi tin thử tới người nhận đã liên kết.');
    } catch (err) {
      if (!alive.current) return;
      setError(err?.message || 'Chưa cập nhật được kết nối Telegram.');
      if (err?.isConflict) void query.refetch();
    } finally { lock.current = false; if (alive.current) setBusy(''); }
  }

  const linkContent = (
    <div className="in-showcase-pad in-showcase-stack">
      {linked ? <p role="status">Tài khoản {status.recipient_label} đã xác nhận nhận nhắc cho {member.name}.</p> : <>
        <p>Mở liên kết hoặc quét QR bằng điện thoại của người nhận, bấm Start rồi xác nhận trong Telegram.</p>
        {!expired && link?.qr && <svg className="in-telegram-qr" viewBox={`0 0 ${link.qr.size} ${link.qr.size}`} role="img" aria-label={`QR kết nối Telegram cho ${member.name}`}>
          <rect width={link.qr.size} height={link.qr.size} fill="white" />
          <path d={link.qr.path} fill="black" />
        </svg>}
        {safeUrl && <>
          <a className="btn btn-dark in-telegram-open" href={safeUrl} target="_blank" rel="noopener noreferrer">Mở Telegram</a>
          <input aria-label="Liên kết Telegram" value={safeUrl} readOnly onFocus={(event) => event.target.select()} />
        </>}
        {link?.expires_at && <p className="fine-print">Liên kết dùng một lần, hết hạn lúc {new Date(link.expires_at * 1000).toLocaleTimeString('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh', hour: '2-digit', minute: '2-digit' })}.</p>}
        <p role="status">{LABELS[status?.state] || 'Đang chờ'}</p>
        {expired && <Button variant="dark" disabled={Boolean(busy)} onClick={() => void act('create')}>Tạo liên kết mới</Button>}
        {status?.demo && <Button variant="outline" disabled={Boolean(busy)} onClick={() => void act('confirmDemo')}>Mô phỏng xác nhận</Button>}
      </>}
      {error && <ErrorBanner message={error} />}
      {!inline && <Button variant="outline" onClick={() => setLink(null)}>Đóng</Button>}
    </div>
  );

  return (
    <section className="in-panel narrow in-telegram-panel" aria-label={`Telegram của ${member.name}`}>
      <div className="panel-head">
        <h2>Thông báo Telegram</h2>
        <Badge tone={linked ? 'techOk' : 'neutral'}>{LABELS[status?.state] || 'Đang kiểm tra'}</Badge>
      </div>
      <div className="in-showcase-pad in-showcase-stack">
        {query.isLoading && <Skeleton rows={1} label="Đang kiểm tra Telegram…" />}
        {query.error && <ErrorBanner message={query.error.message} onRetry={() => void query.refetch()} />}
        {error && <ErrorBanner message={error} onDismiss={() => setError('')} />}
        {notice && <p role="status">{notice}</p>}
        {linked && <p>Người nhận: <strong>{status.recipient_label}</strong></p>}
        {status?.configured && !status.listener_online && <p role="status">Bộ kết nối Telegram chưa chạy. Mở run_telegram.bat trên máy dự án.</p>}
        {status?.configured && <div className="in-showcase-row">
          {!linked && <Button variant="dark" disabled={Boolean(busy)} onClick={() => void act('create')}>
            {pending ? 'Tạo liên kết mới' : 'Kết nối Telegram'}
          </Button>}
          {linked && <Button variant="outline" disabled={Boolean(busy)} onClick={() => void act('test')}>Gửi thử</Button>}
          {(linked || pending) && <Button variant="text" disabled={Boolean(busy)} onClick={() => setConfirmDisconnect(true)}>
            {linked ? 'Ngắt kết nối' : 'Hủy liên kết đang chờ'}
          </Button>}
          <Button variant="text" disabled={Boolean(busy)} onClick={() => void query.refetch()}>Kiểm tra lại</Button>
        </div>}
        {status?.demo && <p className="fine-print">Minh họa — không kết nối Telegram thật.</p>}
      </div>

      {inline ? (link && linkContent) : <Dialog open={Boolean(link)} title={linked ? 'Đã kết nối Telegram' : `Kết nối Telegram cho ${member.name}`} onClose={() => setLink(null)}>{linkContent}</Dialog>}
      <Dialog open={confirmDisconnect} title={linked ? 'Ngắt kết nối Telegram?' : 'Hủy liên kết đang chờ?'} onClose={() => !busy && setConfirmDisconnect(false)}>
        <div className="in-showcase-pad in-showcase-stack">
          <p>Ngừng kết nối Telegram cho <strong>{member.name}</strong>. Lịch nhắc đã lưu vẫn được giữ.</p>
          {error && <ErrorBanner message={error} />}
          <div className="in-showcase-row">
            <Button variant="outline" disabled={Boolean(busy)} onClick={() => setConfirmDisconnect(false)}>Quay lại</Button>
            <Button variant="danger" disabled={Boolean(busy)} onClick={() => void act('disconnect')}>Xác nhận ngắt kết nối</Button>
          </div>
        </div>
      </Dialog>
    </section>
  );
}
