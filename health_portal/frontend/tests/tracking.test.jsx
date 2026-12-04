import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import App from '../src/app/App.jsx';
import AppProviders from '../src/app/providers.jsx';
import { createApiClient } from '../src/api/client.js';
import { createAppQueryClient } from '../src/app/queryClient.js';
import {
  buildOnsetPayload,
  buildRoutineAnswers,
  formatShortVisitId,
  hasActiveMeasurementRequest,
  parseOnsetToForm,
  pruneDraftAnswers,
} from '../src/features/tracking/trackingUtils.js';

function jsonResponse(payload, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
    text: async () => JSON.stringify(payload),
  };
}

function LocationProbe() {
  const loc = useLocation();
  return <output data-testid="r09-route">{`${loc.pathname}${loc.search}`}</output>;
}

const SAMPLE_QUESTIONNAIRE = {
  version: 'respiratory-intake-draft-v1',
  sections: [
    { id: 'overview', title: '1. Tình trạng hiện tại', description: 'Ghi nhận chung' },
    { id: 'respiratory', title: '2. Hô hấp & dấu hiệu nặng' },
  ],
  questions: [
    {
      id: 'symptom_course',
      section: 'overview',
      kind: 'choice',
      required: true,
      label: 'Diễn tiến triệu chứng',
      options: [
        { value: 'new', label: 'Mới khởi phát' },
        { value: 'worsening', label: 'Nặng lên' },
        { value: 'unknown', label: 'Chưa rõ' },
      ],
    },
    {
      id: 'has_cough',
      section: 'respiratory',
      kind: 'tri_state',
      required: true,
      label: 'Có ho không',
    },
    {
      id: 'cough_duration',
      section: 'respiratory',
      kind: 'choice',
      required: true,
      label: 'Ho kéo dài bao lâu',
      show_if: { question: 'has_cough', equals: true },
      options: [
        { value: 'lt_3d', label: 'Dưới 3 ngày' },
        { value: '3_7d', label: '3 đến 7 ngày' },
      ],
    },
    {
      id: 'cough_productive',
      section: 'respiratory',
      kind: 'tri_state',
      required: false,
      label: 'Ho có đờm không',
      show_if: { question: 'has_cough', equals: true },
    },
    {
      id: 'shortness_of_breath',
      section: 'respiratory',
      kind: 'tri_state',
      required: true,
      label: 'Có khó thở không',
    },
  ],
};

function makeAuthenticatedBaseHandlers({
  memberVersion = 2,
  consentGranted = true,
  visitsList = [],
  onMeasurementPost = vi.fn(),
}) {
  let currentMemberVersion = memberVersion;
  let currentVisits = [...visitsList];

  const baseHandler = async (url, options = {}) => {
    const method = (options.method || 'GET').toUpperCase();
    const body = options.body ? JSON.parse(options.body) : null;

    if (url === '/api/bootstrap') {
      return jsonResponse({ login_ready: false, name: 'An Tâm', control_enabled: false });
    }
    if (url === '/api/session') {
      return jsonResponse({
        demo: true,
        control_enabled: true,
        csrf: 'csrf_r09',
        context: { site_id: 'site_1', login: 'nguoi_van_hanh', role: 'operator' },
      });
    }
    if (url === '/api/family') {
      return jsonResponse({
        members: [
          {
            _id: 'pat_alpha_001',
            display_name: 'Nguyễn Minh An',
            birth: { precision: 'year', value: 1995 },
            consent_granted: consentGranted,
            version: currentMemberVersion,
          },
        ],
        server_time: '2026-12-03T04:00:00+00:00',
      });
    }
    if (url === '/api/family/pat_alpha_001') {
      return jsonResponse({
        patient: {
          _id: 'pat_alpha_001',
          display_name: 'Nguyễn Minh An',
          birth: { precision: 'year', value: 1995 },
          consent_granted: consentGranted,
          version: currentMemberVersion,
        },
      });
    }
    if (url === '/api/family/pat_alpha_001/history') {
      return jsonResponse({ patient_id: 'pat_alpha_001', visits: currentVisits, results: [] });
    }
    if (url === '/api/devices') {
      return jsonResponse({ devices: [], control_enabled: true });
    }
    if (url === '/api/visits?patient_id=pat_alpha_001' && method === 'GET') {
      return jsonResponse({ visits: currentVisits });
    }
    if (url.startsWith('/api/questionnaire') && method === 'GET') {
      return jsonResponse({ questionnaire: SAMPLE_QUESTIONNAIRE });
    }
    if (url.startsWith('/api/measurements') && method === 'POST') {
      onMeasurementPost(url, body);
      return jsonResponse({ error: 'unexpected_start' }, 500);
    }
    return null;
  };

  return {
    baseHandler,
    getMemberVersion: () => currentMemberVersion,
    setMemberVersion: (v) => {
      currentMemberVersion = v;
    },
    setVisits: (next) => {
      currentVisits = next;
    },
    getVisits: () => currentVisits,
  };
}

describe('R09 trackingUtils unit rules', () => {
  it('formats short visit IDs safely without exposing raw prefix', () => {
    expect(formatShortVisitId('asm_1a2b3c4d5e6f7a8b9c0d')).toBe('LS-7A8B-9C0D');
    expect(formatShortVisitId('')).toBe('—');
  });

  it('prunes conditional answers cleanly when branching parent flips to false or unknown', () => {
    const initial = {
      symptom_course: { type: 'choice', value: 'new' },
      has_cough: { type: 'boolean', value: true },
      cough_duration: { type: 'choice', value: 'lt_3d' },
      cough_productive: { type: 'boolean', value: true },
      shortness_of_breath: { type: 'boolean', value: false },
    };
    const pruned = pruneDraftAnswers(SAMPLE_QUESTIONNAIRE.questions, {
      ...initial,
      has_cough: { type: 'unknown' },
    });
    expect(pruned.symptom_course).toEqual({ type: 'choice', value: 'new' });
    expect(pruned.has_cough).toEqual({ type: 'unknown' });
    expect(pruned.cough_duration).toBeUndefined();
    expect(pruned.cough_productive).toBeUndefined();
  });

  it('converts UTC+7 onset modes accurately across parse and payload building', () => {
    expect(buildOnsetPayload({ onsetMode: 'unknown' })).toEqual({
      valid: true,
      onset: { precision: 'unknown', value: null, source: 'reported' },
      error: '',
    });
    expect(buildOnsetPayload({ onsetMode: 'date', onsetDate: '2026-12-02' })).toEqual({
      valid: true,
      onset: { precision: 'date', value: '2026-12-02', source: 'reported' },
      error: '',
    });
    expect(buildOnsetPayload({ onsetMode: 'instant', onsetInstant: '2026-12-03T08:15' })).toEqual({
      valid: true,
      onset: { precision: 'instant', value: '2026-12-03T08:15:00+07:00', source: 'reported' },
      error: '',
    });

    expect(parseOnsetToForm({ precision: 'instant', value: '2026-12-03T01:15:00+00:00' })).toEqual({
      onsetMode: 'instant',
      onsetDate: '',
      onsetInstant: '2026-12-03T08:15',
    });
  });

  it('keeps routine answers sparse and checks active measurement request blocker', () => {
    expect(buildRoutineAnswers({ timeOfDay: '', activityContext: '', selfNote: '   ' })).toEqual({});
    expect(
      buildRoutineAnswers({
        timeOfDay: 'morning',
        activityContext: 'resting',
        selfNote: 'Ngủ ngon',
      }),
    ).toEqual({
      time_of_day: { type: 'choice', value: 'morning' },
      activity_context: { type: 'choice', value: 'resting' },
      self_note: { type: 'text', value: 'Ngủ ngon' },
    });
    expect(hasActiveMeasurementRequest({}, [{ state: 'pending' }])).toBe(true);
    expect(hasActiveMeasurementRequest({ active_request_id: 'req_1' }, [])).toBe(true);
    expect(hasActiveMeasurementRequest({}, [{ state: 'completed' }])).toBe(false);
  });
});

describe('R09 Routine vs Respiratory Intake flows', () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('defaults to Đo định kỳ with all optional fields empty, retries same operation_id, and never sends START', async () => {
    const user = userEvent.setup();
    const measurementSpy = vi.fn();
    const state = makeAuthenticatedBaseHandlers({ onMeasurementPost: measurementSpy });
    const routinePayloads = [];
    let failFirstRoutine = true;

    const createdRoutineVisit = {
      _id: 'asm_routine_99001122',
      patient_id: 'pat_alpha_001',
      status: 'submitted',
      questionnaire_version: 'family-routine-v1',
      version: 2,
      confirmed_patient: true,
      confirmed_at: '2026-12-03T04:05:00+00:00',
      reason: 'Đo định kỳ',
      answers: {},
      created_at: '2026-12-03T04:05:00+00:00',
      updated_at: '2026-12-03T04:05:00+00:00',
    };

    const fetchMock = vi.fn(async (url, options = {}) => {
      const baseRes = await state.baseHandler(url, options);
      if (baseRes) return baseRes;

      const method = (options.method || 'GET').toUpperCase();
      const body = options.body ? JSON.parse(options.body) : null;

      if (url === '/api/visits/routine' && method === 'POST') {
        routinePayloads.push(body);
        if (failFirstRoutine) {
          failFirstRoutine = false;
          throw new TypeError('Network dropped');
        }
        state.setVisits([createdRoutineVisit]);
        return jsonResponse({ visit: createdRoutineVisit, evaluation: { ready_for_submit: true } }, 201);
      }
      if (url === '/api/visits/asm_routine_99001122' && method === 'GET') {
        return jsonResponse({ visit: createdRoutineVisit, evaluation: { ready_for_submit: true } });
      }
      if (url === '/api/measurements?assessment_id=asm_routine_99001122' && method === 'GET') {
        return jsonResponse({ requests: [] });
      }
      throw new Error(`Unexpected request: ${method} ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const queryClient = createAppQueryClient();

    render(
      <AppProviders queryClient={queryClient} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/tracking']}>
          <LocationProbe />
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    await screen.findByRole('button', { name: /Chuẩn bị đo định kỳ/i });
    expect(screen.queryByText(/Có ho không/)).not.toBeInTheDocument();

    // Must check confirmation first
    const submitBtn = screen.getByRole('button', { name: /Chuẩn bị đo định kỳ/i });
    await user.click(submitBtn);
    expect(await screen.findByText(/Vui lòng xác nhận đã chọn đúng/)).toBeInTheDocument();
    expect(routinePayloads).toHaveLength(0);

    // Check confirmation and submit with empty optional notes -> network failure
    await user.click(screen.getByRole('checkbox'));
    await user.click(submitBtn);
    expect(await screen.findByText(/Chưa kết nối được dịch vụ/)).toBeInTheDocument();
    expect(routinePayloads).toHaveLength(1);
    expect(routinePayloads[0].answers).toEqual({});
    expect(routinePayloads[0].expected_patient_version).toBe(2);
    expect(routinePayloads[0].confirmed).toBe(true);
    const firstOpId = routinePayloads[0].operation_id;
    expect(firstOpId).toBeTruthy();

    // Retry with SAME operation_id -> succeeds cleanly without asking intake questions
    await user.click(submitBtn);
    await screen.findByLabelText('Thông tin lần theo dõi hiện tại');
    expect(routinePayloads).toHaveLength(2);
    expect(routinePayloads[1].operation_id).toBe(firstOpId);
    expect(screen.getByTestId('r09-route').textContent).toBe('/members/pat_alpha_001/tracking/asm_routine_99001122');
    expect(screen.queryByText('LS-9900-1122')).not.toBeInTheDocument();
    expect(measurementSpy).not.toHaveBeenCalled();
  });

  it('creates respiratory intake draft, prunes hidden branches, distinguishes blank vs Chưa rõ, and submits with review', async () => {
    const user = userEvent.setup();
    const state = makeAuthenticatedBaseHandlers({});
    let draftVisit = null;
    const patchPayloads = [];
    const submitPayloads = [];

    const computeEval = (answers) => {
      const missing = [];
      if (!answers.symptom_course) {
        missing.push({ id: 'symptom_course', label: 'Diễn tiến triệu chứng' });
      }
      if (!answers.has_cough) {
        missing.push({ id: 'has_cough', label: 'Có ho không' });
      }
      if (answers.has_cough?.value === true && !answers.cough_duration) {
        missing.push({ id: 'cough_duration', label: 'Ho kéo dài bao lâu' });
      }
      if (!answers.shortness_of_breath) {
        missing.push({ id: 'shortness_of_breath', label: 'Có khó thở không' });
      }
      return {
        in_scope: true,
        out_of_scope_reasons: [],
        missing_required: missing,
        ready_to_submit: missing.length === 0,
      };
    };

    const fetchMock = vi.fn(async (url, options = {}) => {
      const baseRes = await state.baseHandler(url, options);
      if (baseRes) return baseRes;

      const method = (options.method || 'GET').toUpperCase();
      const body = options.body ? JSON.parse(options.body) : null;

      if (url === '/api/visits' && method === 'POST') {
        expect(body.questionnaire_version).toBe('respiratory-intake-draft-v1');
        draftVisit = {
          _id: 'asm_intake_11223344',
          patient_id: 'pat_alpha_001',
          status: 'draft',
          questionnaire_version: 'respiratory-intake-draft-v1',
          version: 1,
          confirmed_patient: true,
          confirmed_at: '2026-12-03T04:10:00+00:00',
          reason: body.reason || 'Ho và theo dõi tại nhà',
          onset: { precision: 'unknown' },
          notes: null,
          answers: {},
          created_at: '2026-12-03T04:10:00+00:00',
          updated_at: '2026-12-03T04:10:00+00:00',
        };
        state.setVisits([draftVisit]);
        return jsonResponse({ visit: draftVisit, evaluation: computeEval(draftVisit.answers) }, 201);
      }
      if (url === '/api/visits/asm_intake_11223344' && method === 'GET') {
        return jsonResponse({ visit: draftVisit, evaluation: computeEval(draftVisit.answers) });
      }
      if (url === '/api/visits/asm_intake_11223344' && method === 'PATCH') {
        patchPayloads.push(body);
        draftVisit = {
          ...draftVisit,
          version: draftVisit.version + 1,
          reason: body.reason ?? draftVisit.reason,
          onset: body.onset ?? draftVisit.onset,
          notes: body.notes ?? draftVisit.notes,
          answers: body.answers ?? {},
        };
        state.setVisits([draftVisit]);
        return jsonResponse({ visit: draftVisit, evaluation: computeEval(draftVisit.answers) });
      }
      if (url === '/api/visits/asm_intake_11223344/submit' && method === 'POST') {
        submitPayloads.push(body);
        draftVisit = {
          ...draftVisit,
          version: draftVisit.version + 1,
          status: 'submitted',
          submitted_at: '2026-12-03T04:12:00+00:00',
        };
        state.setVisits([draftVisit]);
        return jsonResponse({ visit: draftVisit, evaluation: computeEval(draftVisit.answers) });
      }
      if (url === '/api/measurements?assessment_id=asm_intake_11223344' && method === 'GET') {
        return jsonResponse({ requests: [] });
      }
      throw new Error(`Unexpected request: ${method} ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const queryClient = createAppQueryClient();

    render(
      <AppProviders queryClient={queryClient} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/tracking']}>
          <App />
        </MemoryRouter>
      </AppProviders>,
    );

    // Switch to Ghi nhận tình trạng
    await user.click(await screen.findByRole('button', { name: /Ghi nhận tình trạng/i }));
    await screen.findByRole('button', { name: /Tạo bản nháp & mở bảng hỏi/i });
    await user.type(screen.getByLabelText(/Mục đích hoặc tình trạng ban đầu/), 'Ho khan nhẹ từ tối qua');
    await user.click(screen.getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: /Tạo bản nháp & mở bảng hỏi/i }));

    // Draft editor loads
    await screen.findByText('1. Tình trạng hiện tại');

    // Toggle has_cough = Có -> conditional cough_duration appears -> select 'lt_3d' -> flip has_cough = Không -> cough_duration disappears and prunes!
    const coughGroup = screen.getByRole('group', { name: 'Có ho không' });
    await user.click(within(coughGroup).getByRole('button', { name: 'Có' }));
    const durationSelect = await screen.findByLabelText(/Ho kéo dài bao lâu/);
    await user.selectOptions(durationSelect, 'lt_3d');
    await user.click(within(coughGroup).getByRole('button', { name: 'Không' }));
    expect(screen.queryByLabelText(/Ho kéo dài bao lâu/)).not.toBeInTheDocument();

    // Save draft now and verify cough_duration was pruned from PATCH payload
    await user.click(screen.getByRole('button', { name: 'Lưu nháp' }));
    await waitFor(() => expect(patchPayloads).toHaveLength(1));
    expect(patchPayloads[0].answers.has_cough).toEqual({ type: 'boolean', value: false });
    expect(patchPayloads[0].answers.cough_duration).toBeUndefined();

    // Go to Review step while required questions are still blank -> submit button disabled with missing notice
    await user.click(screen.getByRole('button', { name: /Kiểm tra lại thông tin/i }));
    expect(await screen.findByText(/Còn 2 câu bắt buộc chưa trả lời/)).toBeInTheDocument();
    const finalSubmit = screen.getByRole('button', { name: /Xác nhận thông tin & tiếp tục/i });
    expect(finalSubmit).toBeDisabled();

    // Return to edit and complete required fields (including choosing Chưa rõ on shortness_of_breath)
    await user.click(screen.getByRole('button', { name: /Quay lại chỉnh sửa/i }));
    await user.selectOptions(screen.getByLabelText(/Diễn tiến triệu chứng/), 'new');
    const breathGroup = screen.getByRole('group', { name: 'Có khó thở không' });
    await user.click(within(breathGroup).getByRole('button', { name: 'Chưa rõ' }));

    // Review & submit
    await user.click(screen.getByRole('button', { name: /Kiểm tra lại thông tin/i }));
    const readySubmit = await screen.findByRole('button', { name: /Xác nhận thông tin & tiếp tục/i });
    expect(readySubmit).toBeEnabled();
    await user.click(readySubmit);

    await screen.findByLabelText('Thông tin lần theo dõi hiện tại');
    expect(submitPayloads).toHaveLength(1);
    expect(submitPayloads[0].expected_version).toBe(3);
    expect(patchPayloads[1].answers.shortness_of_breath).toEqual({ type: 'unknown', value: null });
  });

  it('restores an open visit on deep link / reload without duplicate creation and blocks cancel when active request exists', async () => {
    const user = userEvent.setup();
    const olderRoutineVisit = {
      _id: 'asm_oldroutine1234',
      patient_id: 'pat_alpha_001',
      status: 'submitted',
      questionnaire_version: 'family-routine-v1',
      version: 4,
      confirmed_patient: true,
      reason: 'Đo định kỳ buổi sáng',
      answers: {
        time_of_day: { value: 'morning' },
      },
      active_request_id: 'req_busy_01',
      created_at: '2026-12-03T01:00:00+00:00',
      updated_at: '2026-12-03T01:05:00+00:00',
    };
    const state = makeAuthenticatedBaseHandlers({ visitsList: [olderRoutineVisit] });
    const postSpy = vi.fn();

    const fetchMock = vi.fn(async (url, options = {}) => {
      const baseRes = await state.baseHandler(url, options);
      if (baseRes) return baseRes;
      const method = (options.method || 'GET').toUpperCase();
      if ((url === '/api/visits' || url === '/api/visits/routine') && method === 'POST') {
        postSpy(url);
      }
      if (url === '/api/visits/asm_oldroutine1234' && method === 'GET') {
        return jsonResponse({ visit: olderRoutineVisit, evaluation: { ready_for_submit: true } });
      }
      if (url === '/api/measurements?assessment_id=asm_oldroutine1234' && method === 'GET') {
        return jsonResponse({
          requests: [{ _id: 'req_busy_01', assessment_id: 'asm_oldroutine1234', state: 'pending' }],
        });
      }
      throw new Error(`Unexpected request: ${method} ${url}`);
    });

    const client = createApiClient({ fetchImpl: fetchMock });
    const queryClient = createAppQueryClient();

    render(
      <AppProviders queryClient={queryClient} client={client} sessionPollIntervalMs={0}>
        <MemoryRouter initialEntries={['/members/pat_alpha_001/tracking/asm_oldroutine1234']}>
          <App />
          <LocationProbe />
        </MemoryRouter>
      </AppProviders>,
    );

    await screen.findByLabelText('Thông tin lần theo dõi hiện tại');
    expect(screen.queryByText('LS-TINE-1234')).not.toBeInTheDocument();
    // Preserves original routine schema rather than migrating to respiratory intake
    expect(screen.queryByText(/family-routine-v1/)).not.toBeInTheDocument();
    expect(screen.getByText(/Phải hủy yêu cầu đo đang chờ trên ESP32/)).toBeInTheDocument();

    const cancelBtn = screen.getByRole('button', { name: 'Hủy lần theo dõi' });
    expect(cancelBtn).toBeDisabled();
    expect(postSpy).not.toHaveBeenCalled();

    // User can explicitly choose to start a new visit from the ready/waiting panel
    await user.click(screen.getByRole('button', { name: /Tạo lượt theo dõi khác/i }));
    await screen.findByRole('button', { name: /Chuẩn bị đo định kỳ/i });
    expect(screen.getByTestId('r09-route').textContent).toBe('/members/pat_alpha_001/tracking');
  });
});
