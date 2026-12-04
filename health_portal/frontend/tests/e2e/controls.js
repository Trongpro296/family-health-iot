const status = document.querySelector('#status');
for (const button of document.querySelectorAll('button[data-action]')) {
  button.addEventListener('click', async () => {
    if (location.origin !== 'http://127.0.0.1:5180') {
      status.textContent = 'Từ chối: chỉ chạy trên R16 RAM 5180';
      return;
    }
    for (const control of document.querySelectorAll('button')) control.disabled = true;
    try {
      const session = await fetch('/api/session', { credentials: 'same-origin' });
      const context = await session.json();
      if (!session.ok || context.demo !== true) throw new Error('Cần mở bản minh họa RAM trước');
      const endpoint = button.dataset.action === 'offline_next' ? '/api/r16/offline-next' : button.dataset.action === 'online' ? '/api/r16/online' : '/api/r16/control';
      const response = await fetch(endpoint, {
        method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': context.csrf },
        body: JSON.stringify({ action: button.dataset.action, patient_id: document.querySelector('#patient').value }),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Chưa thực hiện được');
      status.textContent = `Đã thực hiện ${result.action} · RAM only`;
    } catch (error) {
      status.textContent = error.message;
    } finally {
      for (const control of document.querySelectorAll('button')) control.disabled = false;
    }
  });
}
