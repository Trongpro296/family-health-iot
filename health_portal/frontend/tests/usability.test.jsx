import { describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import ConnectionStatus from '../src/components/ui/ConnectionStatus.jsx';
import OverviewPage from '../src/features/overview/OverviewPage.jsx';

function Wrap({ children }) {
  return <QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}>{children}</QueryClientProvider>;
}

describe('Family usability and connection diagnostics', () => {
  it('does not claim collector or stale ESP32 is ready when only website is reachable', async () => {
    const getConnection=vi.fn(async()=>({connection:{website:'online',collector:'stale',mqtt:'unknown'}}));
    render(<Wrap><ConnectionStatus api={{devices:{getConnection}}} generation={1} siteId="site_a"
      device={{ready_for_request:true,observed_at:'2020-01-01T00:00:00Z'}} /></Wrap>);
    expect(await screen.findByText(/Mở run_collector.bat/)).toBeInTheDocument();
    expect(screen.getByText('Cần kiểm tra lại')).toBeInTheDocument();
    expect(screen.queryByText('Sẵn sàng đo')).not.toBeInTheDocument();
  });

  it('distinguishes website loss from stopped collector without inventing device state', async () => {
    const getConnection=vi.fn(async()=>{throw new TypeError('offline');});
    render(<Wrap><ConnectionStatus api={{devices:{getConnection}}} generation={1} siteId="site_a" /></Wrap>);
    expect(await screen.findByText('Mất kết nối')).toBeInTheDocument();
    expect(screen.getByText(/Không liên hệ được website/)).toBeInTheDocument();
    expect(screen.queryByText(/Mở run_collector/)).not.toBeInTheDocument();
  });

  it('distinguishes running worker with disconnected MQTT and cancels health query on unmount', async () => {
    const getConnection=vi.fn(async()=>({connection:{website:'online',collector:'online',mqtt:'disconnected'}}));
    const {unmount}=render(<Wrap><ConnectionStatus api={{devices:{getConnection}}} generation={1} siteId="site_a" /></Wrap>);
    expect(await screen.findByText('Chưa nối MQTT')).toBeInTheDocument();
    const calls=getConnection.mock.calls.length;unmount();
    expect(getConnection).toHaveBeenCalledTimes(calls);
    let signal;
    const pending=vi.fn(({signal:s})=>{signal=s;return new Promise((resolve,reject)=>s.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError'))));});
    const view=render(<Wrap><ConnectionStatus api={{devices:{getConnection:pending}}} generation={2} siteId="site_b" /></Wrap>);
    await waitFor(()=>expect(pending).toHaveBeenCalledOnce());view.unmount();expect(signal.aborted).toBe(true);
  });

  it('shows no invented reminder time or result link until a saved complete result exists', async () => {
    const user=userEvent.setup();const start=vi.fn();const member={id:'pat_a',name:'Ngọc Mai',shortId:'HS-1234-5678',initials:'NM',birth:'1998',date:'Chưa có lần đo',time:'—',pulse:'—',oxygen:'—',temp:'—',reminder:null};
    render(<OverviewPage members={[member]} activeMember={member} activeMemberId={member.id}
      memberWithLatestMetrics={member} onStartTrackingForMember={start} />);
    expect(screen.queryByText('20:00')).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:/Xem kết quả|Xem chi tiết phiên/})).not.toBeInTheDocument();
    await user.click(screen.getByRole('button',{name:/Đo lần đầu/}));expect(start).toHaveBeenCalledWith('pat_a');
    expect(screen.queryByText(/Cache theo|không tổng toàn site/)).not.toBeInTheDocument();
  });
});
