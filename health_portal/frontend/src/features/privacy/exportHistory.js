export function downloadHistory(payload, patientId, shortId) {
  if (!payload || payload.patient_id !== patientId || payload.member?._id !== patientId) {
    throw new Error('Bản xuất không khớp hồ sơ đã xác nhận. Chưa tải tệp.');
  }
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `an-tam-${String(shortId).replace(/[^A-Za-z0-9-]/g, '')}-history.json`;
  document.body.appendChild(link);
  try { link.click(); } finally {
    link.remove();
    // Let the browser start the local download before releasing its object URL.
    globalThis.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}
