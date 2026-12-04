import { useState } from 'react';
import { Button, DetailsPanel, Icon } from '../../components/ui/index.js';
import WaveformPanel from '../charts/WaveformPanel.jsx';
import JournalForm from './JournalForm.jsx';
import MetricCards from './MetricCards.jsx';
import {
  canRemeasureResult,
  formatVnDateTime,
} from './resultsUtils.js';

export default function ResultDetail({
  member,
  visit,
  result,
  requests = [],
  api,
  sessionGeneration,
  siteId,
  hasActiveRequest = false,
  canStartRemeasure = true,
  onStartRemeasure,
  onNewVisit,
  onOpenTrackingVisit,
  onOpenHistory,
  onBackToList,
  onJournalSaved,
  onReloadVisit,
  attemptHistoryContent = null,
}) {
  const [chartState, setChartState] = useState({ resultId: '', open: false });

  if (!result) return null;

  const chartOpen = chartState.resultId === result._id ? chartState.open : false;
  const setChartOpen = (nextOpen) => setChartState({ resultId: result._id, open: nextOpen });

  const { date, time } = formatVnDateTime(result.computed_at);
  const showRemeasure =
    Boolean(onStartRemeasure) &&
    canStartRemeasure &&
    canRemeasureResult(result, visit, requests);

  return (
    <div id="result-detail" className="in-focus-stack" tabIndex={-1}>
      <section className="in-panel" aria-label="Kết quả phiên đo đã lưu">
        <div className="panel-head">
          <div>
            <span className="in-strip-eyebrow">
              Kết quả đã lưu
            </span>
            <h2>
              {date} · {time}
            </h2>
            <p>
              {member?.name}
              {visit?.reason ? ` · ${visit.reason}` : ''}
            </p>
          </div>
        </div>

        <div className="in-showcase-pad">
          <MetricCards result={result} />

          <div className="in-showcase-row">
            {onBackToList && (
              <Button variant="outline" onClick={onBackToList}>
                ← Quay lại danh sách
              </Button>
            )}
            {showRemeasure && (
              <Button variant="dark" onClick={onStartRemeasure}>
                Đo lại phiên chưa đạt <Icon name="arrow" size={16} />
              </Button>
            )}
            {onNewVisit && (
              <Button variant={showRemeasure ? 'outline' : 'dark'} onClick={onNewVisit}>
                <Icon name="plus" size={15} /> Đo định kỳ mới
              </Button>
            )}
            {onOpenTrackingVisit && visit?._id && (
              <Button variant="outline" onClick={() => onOpenTrackingVisit(visit._id)}>
                Mở lượt &amp; đo lại
              </Button>
            )}
            {onOpenHistory && (
              <Button variant="text" onClick={onOpenHistory}>
                Xem tất cả lịch sử
              </Button>
            )}
          </div>

          <DetailsPanel
            summary="Biểu đồ tín hiệu và nhiệt độ"
            open={chartOpen}
            onToggle={setChartOpen}
          >
            <WaveformPanel
              result={result}
              memberId={member?.id || ''}
              api={api}
              enabled={chartOpen}
              sessionGeneration={sessionGeneration}
              siteId={siteId}
            />
          </DetailsPanel>

          {attemptHistoryContent && (
            <DetailsPanel summary="Lịch sử các lần đo">
              {attemptHistoryContent}
            </DetailsPanel>
          )}
        </div>
      </section>

      {visit?._id && api && (
        <JournalForm
          key={`${visit._id}-journal`}
          visit={visit}
          hasActiveRequest={hasActiveRequest}
          api={api}
          onSaved={onJournalSaved}
          onReloadVisit={onReloadVisit}
        />
      )}
    </div>
  );
}
