const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'content-type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  const text = await response.text();
  let data = null;

  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!response.ok) {
    const detail = data?.detail || `${response.status} ${response.statusText}`;
    throw new Error(Array.isArray(detail) ? detail.map((item) => item.msg).join(', ') : detail);
  }

  return data;
}

function post(path, body = {}) {
  return request(path, {
    method: 'POST',
    body: JSON.stringify(body),
  });
}

export const api = {
  health: () => request('/health'),
  vehicles: () => request('/vehicles'),
  worlds: () => request('/worlds'),
  scenarios: () => request('/scenarios'),
  startSimulator: (payload) => post('/sim/start', payload),
  stopSimulator: () => post('/sim/stop'),
  connectQgc: (payload) => post('/gcs/qgc/connect', payload),
  connectHerelink: (payload) => post('/gcs/herelink/connect', payload),
  uploadMission: (payload) => post('/mission/upload', payload),
  applyScenario: (payload) => post('/scenario/apply', payload),
  listLogSessions: () => request('/logs/sessions'),
  listReportSessions: () => request('/reports/sessions'),
  generateReport: (payload) => post('/reports/generate', payload),
};
