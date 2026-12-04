import { useQuery } from '@tanstack/react-query';
import Button from './Button.jsx';
import { queryKeys } from '../../app/queryClient.js';

export default function ConnectionStatus({ api, generation, siteId, device, onRefreshDevices }) {
  const health = useQuery({
    queryKey: ['scope', generation, siteId || 'no-site', 'connection'],
    queryFn: ({ signal }) => api.devices.getConnection({ signal }),
    enabled: Boolean(api?.devices?.getConnection),
    refetchInterval: 5000,
    refetchIntervalInBackground: false,
    retry: false,
  });
  const status = health.data?.connection;
  const devices = useQuery({
    queryKey: queryKeys.devices(generation, siteId, null),
    queryFn: ({ signal }) => api.devices.listDevices(null, { signal }),
    enabled: Boolean(api?.devices?.listDevices),
    refetchInterval: 5000,
    refetchIntervalInBackground: false,
    retry: false,
  });
  const currentDevice = devices.data?.devices?.find(d => (d._id || d.device_id) === (device?._id || device?.device_id))
    || devices.data?.devices?.[0] || device;
  const webLost = Boolean(health.error);
  const workerOnline = !webLost && status?.collector === 'online';
  const mqttOnline = workerOnline && status?.mqtt === 'online';
  const observed = currentDevice?.observed_at ? Date.parse(currentDevice.observed_at) : NaN;
  const age = Math.max(health.dataUpdatedAt, devices.dataUpdatedAt) - observed;
  const fresh = Number.isFinite(observed) && age >= -5000 && age < 15000;
  const deviceLabel = !currentDevice ? 'Chưa có thiết bị' : !fresh ? 'Cần kiểm tra lại'
    : currentDevice.busy ? 'Đang bận' : currentDevice.ready_for_request ? 'Sẵn sàng đo' : 'Chưa sẵn sàng';
  const workerLabel = webLost ? 'Chưa rõ' : health.isPending ? 'Đang kiểm tra…'
    : workerOnline ? mqttOnline ? 'Đang kết nối' : 'Chưa nối MQTT' : 'Chưa có tín hiệu';
  const help = webLost ? 'Không liên hệ được website. Kiểm tra cửa sổ run.bat.'
    : !health.isPending && !workerOnline ? 'Mở run_collector.bat nếu bộ kết nối chưa chạy.'
    : workerOnline && !mqttOnline ? 'Kiểm tra Internet và kết nối MQTT của collector.' : '';
  return <section className="in-connection-status" aria-label="Kết nối hệ thống">
    <div className="in-connection-items">
      <span><i className={webLost ? 'is-warn' : 'is-ok'} aria-hidden="true" />Website <strong>{webLost ? 'Mất kết nối' : 'Đang hoạt động'}</strong></span>
      <span><i className={mqttOnline ? 'is-ok' : 'is-warn'} aria-hidden="true" />Bộ kết nối <strong>{workerLabel}</strong></span>
      <span><i className={fresh && currentDevice?.ready_for_request ? 'is-ok' : 'is-warn'} aria-hidden="true" />ESP32 <strong>{webLost ? 'Chưa rõ' : deviceLabel}</strong></span>
    </div>
    {help && <p role="status">{help}</p>}
    {status?.demo && <small>Minh họa</small>}
    <Button variant="text" onClick={() => { void health.refetch(); if (api?.devices?.listDevices) void devices.refetch(); else void onRefreshDevices?.(); }}>Kiểm tra lại</Button>
  </section>;
}
