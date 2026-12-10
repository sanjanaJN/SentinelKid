const RAW_API = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').trim().replace(/\/+$/, '');
const API_BASE = /^https?:\/\//i.test(RAW_API) ? RAW_API : `https://${RAW_API}`;
const WS_BASE = import.meta.env.VITE_WS_URL || API_BASE.replace(/^http/, 'ws');

export function getApiBase() {
  return API_BASE;
}

export function getWsBase() {
  return WS_BASE;
}

export async function apiRequest(path, { method = 'GET', body = null, token = null } = {}) {
  const headers = {};
  if (body !== null) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (networkErr) {
    throw new Error(
      `Could not reach the SentinelKid server at ${API_BASE}. Make sure the backend is running.`
    );
  }

  if (response.status === 204) {
    return null;
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    const detail =
      data?.detail && typeof data.detail === 'string'
        ? data.detail
        : `Request failed with status ${response.status}. Check your input and try again.`;
    const err = new Error(detail);
    err.status = response.status;
    throw err;
  }

  return data;
}
