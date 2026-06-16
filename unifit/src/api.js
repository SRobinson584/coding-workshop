// Thin API client for the ACME Performance & Development backend.
// In development, requests to /api/* are proxied to http://localhost:8000
// via the "proxy" field in package.json.

const BASE = process.env.REACT_APP_API_BASE || "";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${detail}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  health: () => request("/api/health"),
  listEmployees: (q = "") =>
    request(`/api/employees${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  getEmployee: (id) => request(`/api/employees/${id}`),
  listReviews: (id) => request(`/api/employees/${id}/reviews`),
  skillGaps: () => request("/api/analytics/skill-gaps"),
};
