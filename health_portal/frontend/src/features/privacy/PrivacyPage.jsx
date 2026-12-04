import { useEffect, useRef, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { queryKeys } from '../../app/queryClient.js';
import { Badge, Button, Dialog, EmptyState, ErrorBanner, Field } from '../../components/ui/index.js';
import DeletionStatus from './DeletionStatus.jsx';
import { downloadHistory } from './exportHistory.js';

export default function PrivacyPage(props) {
  const { member, jobId, isAdmin, api, sessionGeneration, siteId, onClearJob } = props;
  if (jobId) return isAdmin
    ? <DeletionStatus jobId={jobId} api={api} sessionGeneration={sessionGeneration} siteId={siteId} onBack={onClearJob} />
    : <section className="in-panel"><div className="in-showcase-pad"><p>Chỉ admin được kiểm tra công việc xóa dữ liệu.</p><Button onClick={onClearJob}>Quay lại</Button></div></section>;
  if (!member) return <EmptyState title="Cần chọn thành viên" description="Chọn đúng hồ sơ trước khi xuất hoặc gửi yêu cầu xóa." actionLabel="Mở danh sách thành viên" onAction={props.onOpenMembers} />;
  return <MemberPrivacy key={`${sessionGeneration}:${member.id}`} {...props} />;
}

function MemberPrivacy({ member, members = [], isAdmin, api, sessionGeneration, siteId, onSelectMember, onRefreshMember, onSaved, onApproved, onNotify }) {
  const [dialog, setDialog] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const [typedCode, setTypedCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [conflict, setConflict] = useState(false);
  const [exportInfo, setExportInfo] = useState(null);
  const [requestedLocally, setRequestedLocally] = useState(false);
  const mounted = useRef(true);
  const lock = useRef(false);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
  const requested = requestedLocally || member.privacyRequest?.state === 'requested';
  const history = useQuery({
    queryKey: queryKeys.memberHistory(sessionGeneration, siteId, member.id, {}),
    queryFn: ({ signal }) => api.family.getHistory(member.id, { signal }),
    enabled: Boolean(api && isAdmin),
  });
  const active = (history.data?.visits || []).some(v => Boolean(v.active_request_id));
  const approvalBlocked = !requested || active || history.isPending || Boolean(history.error);

  function open(next) { setConfirmed(false); setTypedCode(''); setError(''); setConflict(false); setDialog(next); }
  async function reloadMember() {
    setBusy(true);
    try { await onRefreshMember?.(member.id); await history.refetch(); if (mounted.current) { setConflict(false); setError(''); } }
    catch (err) { if (mounted.current) setError(err.message); }
    finally { if (mounted.current) setBusy(false); }
  }
  async function act(event) {
    event.preventDefault();
    if (lock.current || !confirmed || (dialog === 'approve' && (!isAdmin || approvalBlocked || typedCode !== member.shortId))) return;
    lock.current = true; setBusy(true); setError(''); setConflict(false);
    try {
      if (dialog === 'export') {
        const res = await api.privacy.exportHistory(member.id, { confirmedPatientId: member.id });
        if (!mounted.current) return;
        downloadHistory(res.export, member.id, member.shortId);
        setExportInfo(res.export);
        setDialog('');
        onNotify?.('Đã chuẩn bị tệp JSON tải về cho đúng hồ sơ.');
      } else if (dialog === 'request') {
        const res = await api.privacy.requestDeletion(member.id, { expectedVersion: member.version });
        if (!mounted.current) return;
        setRequestedLocally(true);
        setDialog('');
        await onSaved?.(res.patient);
        onNotify?.('Đã gửi yêu cầu; chờ admin xem xét, dữ liệu chưa bị xóa.');
      } else if (dialog === 'approve') {
        const res = await api.privacy.approveDeletion(member.id, { confirmedPatientId: member.id, expectedVersion: member.version });
        if (!mounted.current) return;
        if (!res.job_id) throw new Error('Máy chủ chưa trả mã công việc. Kiểm tra trạng thái trước khi thao tác lại.');
        onApproved?.(res);
      }
    } catch (err) {
      if (mounted.current) {
        setConflict(err.status === 409);
        setError(err.message || 'Chưa hoàn thành thao tác.');
      }
    } finally { lock.current = false; if (mounted.current) setBusy(false); }
  }

  const errorBanner = error && <ErrorBanner title={conflict ? 'Trạng thái hoặc phiên bản đã thay đổi (409)' : 'Chưa hoàn thành thao tác'} message={error} retryLabel="Tải lại hồ sơ & trạng thái" onRetry={() => void reloadMember()} />;
  return <div className="in-focus-stack">
    <section className="in-panel">
      <div className="panel-head"><div><h2>Dữ liệu của {member.name}</h2><p>{member.birth}</p></div><Badge tone="neutral">{isAdmin ? 'Admin' : 'Operator'}</Badge></div>
      <div className="in-showcase-pad"><Field label="Thành viên quản lý dữ liệu" renderControl={p => <select {...p} value={member.id} onChange={e => onSelectMember?.(e.target.value)}>{members.map(m => <option key={m.id} value={m.id}>{m.name} ({m.birth})</option>)}</select>} />
        <h3>Phạm vi truy cập hiện hành</h3><p>Operator và admin trong cùng không gian đều có thể xem hồ sơ. Hiện chưa có quyền riêng từng thành viên hoặc liên kết chia sẻ công khai.</p>
        <p>Tệp JSON tải về có thể chứa lời khai, ghi chú và kết quả. Chỉ lưu trên thiết bị bạn kiểm soát. Ứng dụng không thu hồi được bản đã tải về và không tự gửi tệp tới dịch vụ bên ngoài.</p>
        {errorBanner}
      </div>
      <div className="privacy-block"><h3>Xuất lịch sử JSON</h3><p>Bản xuất do máy chủ tạo cho một hồ sơ, gồm lời khai và các kết quả được lưu, kể cả các phiên thiếu chỉ số bị ẩn trên màn hình lịch sử.</p><Button variant="outline" onClick={() => open('export')} disabled={busy}>Xuất lịch sử JSON</Button>
        {exportInfo && <div role="status"><p>{exportInfo.notice}</p><p>{exportInfo.truncated ? `Bản xuất bị giới hạn: tối đa ${exportInfo.limit_visits} lượt / ${exportInfo.limit_results} kết quả; không phải toàn bộ dữ liệu.` : 'Máy chủ không báo cắt bớt dữ liệu trong bản xuất này.'}</p></div>}
      </div>
      <div className="privacy-block"><h3>Yêu cầu xóa dữ liệu</h3>{requested ? <><Badge tone="warning">Đã yêu cầu · Chờ admin</Badge><p>Yêu cầu đã được ghi nhận. Hồ sơ vẫn còn; đây chưa phải xác nhận đã xóa.</p></> : <><p>Gửi để admin xem xét; bước này không xóa hồ sơ.</p><Button variant="danger" onClick={() => open('request')} disabled={busy}>Gửi yêu cầu xóa</Button></>}
        <Button variant="text" onClick={() => void reloadMember()} disabled={busy}>Tải lại hồ sơ & trạng thái</Button>
      </div>
      {isAdmin && <div className="in-admin-zone"><div className="in-admin-zone-head"><h3>Phê duyệt yêu cầu xóa hồ sơ</h3><Badge tone="info">Chỉ admin</Badge></div>
        <p>Chỉ phê duyệt sau khi đã có yêu cầu. Nếu có lượt đo đang hoạt động, phải xử lý yêu cầu đo trước; máy chủ kiểm tra lại khi phê duyệt.</p>
        {active && <p role="status">Đang có yêu cầu đo hoạt động; chưa được phê duyệt xóa.</p>}
        {history.error && <ErrorBanner message={history.error.message} onRetry={() => void history.refetch()} />}
        <Button variant="danger" disabled={busy || approvalBlocked} onClick={() => open('approve')}>Phê duyệt xóa hồ sơ (Admin)</Button>
      </div>}
    </section>
    <Dialog open={Boolean(dialog)} title={dialog === 'export' ? 'Xác nhận xuất lịch sử' : dialog === 'approve' ? 'Xác nhận phê duyệt xóa' : 'Xác nhận gửi yêu cầu xóa'} onClose={() => { if (!busy) setDialog(''); }}>
      <form className="in-form" onSubmit={act}><p>Hồ sơ: <strong>{member.name}</strong> · {member.birth} · <strong>{member.shortId}</strong></p>
        <p>{dialog === 'approve' ? 'Máy chủ sẽ tạo công việc xóa. Pending không có nghĩa đã xóa; bộ xử lý có thể đang tắt. Bản đã tải về không được thu hồi.' : dialog === 'export' ? 'Tải tệp JSON về thiết bị này; không gửi tới dịch vụ bên ngoài.' : 'Chỉ gửi yêu cầu cho admin xem xét. Dữ liệu chưa bị xóa ở bước này.'}</p>
        <label className="in-checkbox-row"><input type="checkbox" checked={confirmed} onChange={e => setConfirmed(e.target.checked)} disabled={busy} />Đã đối chiếu đúng {member.name} · {member.shortId}</label>
        {dialog === 'approve' && <Field label={`Nhập mã ${member.shortId} để phê duyệt`} renderControl={p => <input {...p} value={typedCode} onChange={e => setTypedCode(e.target.value)} disabled={busy} autoComplete="off" />} />}
        {errorBanner}
        <div className="in-showcase-row"><Button variant="outline" onClick={() => setDialog('')} disabled={busy}>Quay lại</Button><Button type="submit" variant={dialog === 'export' ? 'dark' : 'danger'} loading={busy} disabled={!confirmed || (dialog === 'approve' && typedCode !== member.shortId)}>{dialog === 'export' ? 'Tải JSON về máy' : dialog === 'approve' ? 'Xác nhận phê duyệt' : 'Xác nhận gửi yêu cầu'}</Button></div>
      </form>
    </Dialog>
  </div>;
}
