import SignalChart from './SignalChart.jsx';

export default function TemperatureChart({
  title = 'Nhiệt độ bề mặt',
  series = [],
  color = '#d88b25',
}) {
  return (
    <SignalChart
      title={title}
      series={series}
      color={color}
      unit="°C"
      xLabel="Thời gian (giây)"
      digits={2}
    />
  );
}
