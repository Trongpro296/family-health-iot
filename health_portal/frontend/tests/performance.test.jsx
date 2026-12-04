import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient, queryKeys } from '../src/app/queryClient.js';
import { useSession } from '../src/hooks/useSession.js';
import WaveformPanel from '../src/features/charts/WaveformPanel.jsx';
import { computeSignalSeries } from '../src/features/charts/chartUtils.js';
import RouteLoadBoundary from '../src/components/ui/RouteLoadBoundary.jsx';
import ResultDetail from '../src/features/results/ResultDetail.jsx';

vi.mock('../src/features/charts/chartUtils.js', async (original) => {
  const module = await original();
  return { ...module, computeSignalSeries: vi.fn(module.computeSignalSeries) };
});

const response = (data, status = 200) => ({ ok: status < 400, status, json: async () => data, text: async () => JSON.stringify(data) });
const session = { csrf: 'r15_csrf', demo: true, context: { site_id: 'site_r15', role: 'operator', login: 'demo' } };
afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });

describe('R15 scoped requests, bounded polling and waveform cache', () => {
  it('keeps a dirty journal and focus on a newer background version; requires explicit reload before saving', async () => {
    const saveVisitJournal = vi.fn();
    const api = { tracking: { saveVisitJournal } };
    const qc = createAppQueryClient();
    const visit = { _id: 'asm_r15', version: 1, family_journal: { note: 'Đã lưu trước' } };
    const content = value => <QueryClientProvider client={qc}><ResultDetail member={{ id: 'pat_r15' }} visit={value} result={{ _id: 'res_r15', metrics: {} }} api={api} /></QueryClientProvider>;
    const view = render(content(visit));
    const note = screen.getByLabelText('Cảm nhận và ghi chú sau đo Tùy chọn');
    note.focus();
    fireEvent.change(note, { target: { value: 'Bản nháp đang gõ' } });
    view.rerender(content({ ...visit, version: 2, family_journal: { note: 'Người khác vừa lưu' } }));
    expect(note).toHaveValue('Bản nháp đang gõ');
    expect(note).toHaveFocus();
    expect(screen.getByRole('button', { name: 'Lưu nhật ký sau đo' })).toBeDisabled();
    expect(saveVisitJournal).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Tải lại lượt mới nhất' }));
    await waitFor(() => expect(note).toHaveValue('Người khác vừa lưu'));
    expect(screen.getByRole('button', { name: 'Lưu nhật ký sau đo' })).toBeEnabled();
  });
  it('contains route/chunk errors without removing the surrounding shell', () => {
    vi.spyOn(console, 'error').mockImplementation(() => {});
    function FailedChunk() { throw new Error('Failed to fetch dynamically imported module'); }
    render(<><nav>Điều hướng vẫn hoạt động</nav><RouteLoadBoundary><FailedChunk /></RouteLoadBoundary></>);
    expect(screen.getByRole('navigation')).toHaveTextContent('Điều hướng vẫn hoạt động');
    expect(screen.getByRole('alert')).toHaveTextContent('Chưa tải được màn hình');
    expect(screen.getByRole('button', { name: 'Tải lại trang' })).toBeInTheDocument();
  });
  it('does not fetch member lists or history on unrelated routes and dedupes history across filter changes', async () => {
    const fetch = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return response({ login_ready: false });
      if (url === '/api/session') return response(session);
      if (url === '/api/family') return response({ members: [{ _id: 'pat_r15', display_name: 'An', birth: null, consent: { granted: true }, version: 1 }] });
      if (url === '/api/family/pat_r15/telegram') return response({ telegram: { configured: false, state: 'not_configured' } });
      if (url === '/api/family/pat_r15/history') return response({ patient_id: 'pat_r15', results: [], visits: [] });
      throw new Error(`Unexpected request: ${url}`);
    });
    const client = createApiClient({ fetchImpl: fetch });
    render(<MemoryRouter initialEntries={['/members']}><AppProviders client={client} sessionPollIntervalMs={0}><App /></AppProviders></MemoryRouter>);
    await screen.findByRole('heading', { name: /Danh sách thành viên/ });
    expect(fetch.mock.calls.map(([url]) => url).sort()).toEqual(['/api/bootstrap', '/api/family', '/api/family/pat_r15/telegram', '/api/session']);
    fireEvent.click(screen.getByRole('navigation', { name: 'Điều hướng chính' }).querySelectorAll('button')[3]);
    await screen.findByRole('heading', { name: 'Lịch sử kết quả & theo dõi' });
    fireEvent.change(screen.getByLabelText('Từ ngày (UTC+7) Tùy chọn'), { target: { value: '2026-12-01' } });
    expect(fetch.mock.calls.filter(([url]) => url.includes('/history'))).toHaveLength(1);
    expect(fetch.mock.calls.some(([url]) => url.includes('/waveform'))).toBe(false);
  });

  it('does not overlap slow passive session peeks and stops on unmount', async () => {
    vi.useFakeTimers();
    let resolvePeek;
    let peeks = 0;
    const fetch = vi.fn(async (url) => {
      if (url === '/api/bootstrap') return response({});
      peeks += 1;
      if (peeks === 1) return response(session);
      return new Promise(resolve => { resolvePeek = () => resolve(response(session)); });
    });
    const client = createApiClient({ fetchImpl: fetch });
    const view = render(<AppProviders client={client} sessionPollIntervalMs={1000}><p>Phiên</p></AppProviders>);
    await act(async () => {});
    await act(async () => vi.advanceTimersByTimeAsync(5000));
    expect(peeks).toBe(2); // initial restore + one unresolved peek, not five overlapping requests
    await act(async () => resolvePeek());
    await act(async () => vi.advanceTimersByTimeAsync(1000));
    expect(peeks).toBe(3);
    view.unmount();
    await act(async () => vi.advanceTimersByTimeAsync(3000));
    expect(peeks).toBe(3);
  });

  it('only passively peeks during idle and clears scoped cache/CSRF on expiry', async () => {
    vi.useFakeTimers();
    const started = Date.now();
    const fetch = vi.fn(async url => url === '/api/bootstrap' ? response({}) : Date.now() - started >= 5000 ? response({ error: 'expired' }, 401) : response(session));
    const client = createApiClient({ fetchImpl: fetch });
    const qc = createAppQueryClient();
    function Probe() { const { isAuthenticated } = useSession(); return <p>{isAuthenticated ? 'Có phiên' : 'Hết phiên'}</p>; }
    const view = render(<AppProviders client={client} queryClient={qc} sessionPollIntervalMs={1000}><Probe /></AppProviders>);
    await act(async () => {});
    qc.setQueryData(queryKeys.memberHistory(1, 'site_r15', 'pat_r15'), { private: true });
    await act(async () => vi.advanceTimersByTimeAsync(6000));
    expect(screen.getByText('Hết phiên')).toBeInTheDocument();
    expect(client.getCsrfToken()).toBe('');
    expect(qc.getQueriesData({ queryKey: ['scope'] })).toHaveLength(0);
    const count = fetch.mock.calls.length;
    await act(async () => vi.advanceTimersByTimeAsync(10000));
    expect(fetch).toHaveBeenCalledTimes(count);
    expect(fetch.mock.calls.every(([url]) => ['/api/bootstrap', '/api/session'].includes(url))).toBe(true);
    view.unmount();
  });

  it('reuses verified waveform on reopen, avoids recalculation per sample and revalidates after stale time', async () => {
    const qc = createAppQueryClient();
    const waveform = { result_id: 'res_r15', sample_rate_hz: 100, count: 1500, ir: Array(1500).fill(80000), red: Array(1500).fill(70000), filtered: Array.from({ length: 1500 }, (_, i) => ({ t: i / 100, ir_ac: Math.sin(i), red_ac: Math.cos(i) })), temperatures: [] };
    const getWaveform = vi.fn(async () => ({ waveform }));
    const result = { _id: 'res_r15', raw_available: true };
    const renderPanel = enabled => <QueryClientProvider client={qc}><WaveformPanel result={result} memberId="pat_r15" api={{ results: { getWaveform } }} enabled={enabled} sessionGeneration={1} siteId="site_r15" /></QueryClientProvider>;
    const view = render(renderPanel(false));
    expect(getWaveform).not.toHaveBeenCalled();
    view.rerender(renderPanel(true));
    await screen.findByRole('slider');
    const calculations = computeSignalSeries.mock.calls.length;
    for (let i = 1; i <= 20; i++) fireEvent.change(screen.getByRole('slider'), { target: { value: i } });
    expect(computeSignalSeries).toHaveBeenCalledTimes(calculations);
    view.rerender(renderPanel(false));
    view.rerender(renderPanel(true));
    expect(getWaveform).toHaveBeenCalledTimes(1);
    const key = queryKeys.resultWaveform(1, 'site_r15', 'pat_r15', 'res_r15');
    // Age only this cached response; no wall-clock wait or background timer is needed.
    qc.setQueryData(key, { waveform }, { updatedAt: Date.now() - 61_000 });
    view.rerender(renderPanel(false));
    view.rerender(renderPanel(true));
    await waitFor(() => expect(getWaveform).toHaveBeenCalledTimes(2));
    vi.useFakeTimers();
    view.unmount();
    await act(async () => vi.advanceTimersByTimeAsync(120_001));
    expect(qc.getQueryData(key)).toBeUndefined();
    qc.clear();
  });
});
