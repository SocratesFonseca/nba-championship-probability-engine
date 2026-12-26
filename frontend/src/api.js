// With no live API configured, read the JSON exported by
// backend/app/scripts/export_static.py. That is how the public site runs.
const LIVE_API_URL = (import.meta.env.VITE_LIVE_API_URL || "").replace(/\/+$/, "");

function buildUrl(path) {
  return LIVE_API_URL
    ? `${LIVE_API_URL}${path}`
    : `${import.meta.env.BASE_URL}data${path}.json`;
}

async function request(path, errorMessage) {
  const response = await fetch(buildUrl(path));

  if (!response.ok) {
    throw new Error(errorMessage);
  }

  return response.json();
}

export async function getHealth() {
  return request("/health", "Backend health check failed");
}

export async function getDataStatus() {
  return request("/data/status", "Data status check failed");
}

export async function getModelStatus() {
  return request("/models/status", "Model status check failed");
}

export async function getLatestPredictions() {
  return request("/predictions/latest", "Latest predictions could not be loaded");
}

export async function getPredictions(season) {
  return request(
    `/predictions/${encodeURIComponent(season)}`,
    `Predictions for ${season} could not be loaded`,
  );
}
