const BASE_URL = import.meta.env.VITE_CHATBOT_API_URL || process.env.VITE_CHATBOT_API_URL || 'http://localhost:8000';
const DEFAULT_TIMEOUT = parseInt(import.meta.env.VITE_CHATBOT_TIMEOUT_SECONDS || process.env.VITE_CHATBOT_TIMEOUT_SECONDS || '120', 10) * 1000;

async function request(path, { method = 'GET', body = null, userId = null, token = null, timeout = DEFAULT_TIMEOUT } = {}) {
  const url = `${BASE_URL.replace(/\/+$/, '')}/${path.replace(/^\/+/, '')}`;
  const headers = { 'Content-Type': 'application/json' };
  if (userId) headers['x-user-id'] = userId;
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const controller = new AbortController();
  const id = setTimeout(() => controller.abort(), timeout);

  const opts = {
    method,
    headers,
    signal: controller.signal
  };
  if (body) opts.body = JSON.stringify(body);

  try {
    const res = await fetch(url, opts);
    clearTimeout(id);
    const text = await res.text();
    const json = text ? JSON.parse(text) : null;
    if (!res.ok) {
      const err = new Error(`HTTP ${res.status}`);
      err.status = res.status;
      err.body = json;
      throw err;
    }
    return json;
  } catch (e) {
    if (e.name === 'AbortError') {
      const err = new Error('Request timeout');
      err.status = 504;
      throw err;
    }
    throw e;
  }
}

export async function createKpi(kpi, { userId, token, timeout } = {}) {
  return request('/kpis', { method: 'POST', body: kpi, userId, token, timeout });
}

export async function listKpis(filters = {}, { userId, token, timeout } = {}) {
  const qs = new URLSearchParams(filters).toString();
  return request(`/kpis${qs ? `?${qs}` : ''}`, { method: 'GET', userId, token, timeout });
}

export async function runDiagnostic(payload, { userId, token, timeout } = {}) {
  return request('/diagnostics', { method: 'POST', body: payload, userId, token, timeout });
}

export async function sendChat(message, { agent_id = 'tulio', userId, token, timeout } = {}) {
  return request('/chat', { method: 'POST', body: { message, agent_id }, userId, token, timeout });
}

export async function healthCheck() {
  return request('/health', { method: 'GET', timeout: 5000 });
}

export default {
  createKpi,
  listKpis,
  runDiagnostic,
  sendChat,
  healthCheck
};
