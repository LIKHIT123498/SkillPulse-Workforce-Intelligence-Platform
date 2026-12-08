const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

export const skillPulseApi = {
  syncEtl: () => request("/api/etl/sync", { method: "POST" }),
  getDistricts: () => request("/api/districts"),
  getDistrictPlan: (name) => request(`/api/districts/${encodeURIComponent(name)}/plan`),
  getCoursesMatrix: () => request("/api/courses/matrix"),
  analyzeSyllabus: (formData) =>
    request("/api/syllabus/analyze", {
      method: "POST",
      body: formData,
    }),
  validateEmployer: (payload) =>
    request("/api/employer/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
};
