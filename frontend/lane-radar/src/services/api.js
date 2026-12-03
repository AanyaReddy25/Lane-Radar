import { API_BASE_URL, ANALYZE_PATH, RECALCULATE_PATH } from "../config";

export const isApiConfigured = () => Boolean(API_BASE_URL);

export class ApiError extends Error {}

/*
 * Expected JSON from FastAPI (both endpoints):
 * {
 *   "people_count": int, "trolley_count": int,
 *   "full_trolleys": int, "half_trolleys": int, "light_trolleys": int,
 *   "estimated_wait_minutes": number, "queue_category": string,
 *   "annotated_image": "data:image/...;base64,..." | "https://..."   (analyze only)
 * }
 * Adjust field names in normalise() if your backend differs.
 */
function normalise(d) {
  const n = (v) => (v != null && Number.isFinite(Number(v)) ? Number(v) : null);
  const full = n(d.full_trolleys), half = n(d.half_trolleys), light = n(d.light_trolleys);
  return {
    people: n(d.people_count),
    trolleys: n(d.trolley_count) ?? [full, half, light].reduce((a, b) => a + (b || 0), 0),
    full, half, light,
    waitMinutes: n(d.estimated_wait_minutes),
    queueCategory: d.queue_category ?? null,
    annotatedImage: d.annotated_image ?? null,
  };
}

async function request(path, options) {
  if (!isApiConfigured()) {
    throw new ApiError("Backend not connected. Set VITE_API_BASE_URL in your .env file and restart the dev server.");
  }
  let res;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, options);
  } catch {
    throw new ApiError(`Cannot reach the backend at ${API_BASE_URL}. Check that the FastAPI server is running and CORS allows this origin.`);
  }
  if (!res.ok) {
    let detail = "";
    try { const j = await res.json(); detail = typeof j.detail === "string" ? j.detail : ""; } catch { /* ignore */ }
    throw new ApiError(`The backend could not process this request (status ${res.status}). ${detail}`.trim());
  }
  try { return normalise(await res.json()); }
  catch { throw new ApiError("The backend returned a response the app could not read."); }
}

export function analyseImage(file) {
  const body = new FormData();
  body.append("file", file); // multipart/form-data
  return request(ANALYZE_PATH, { method: "POST", body });
}

export function recalculateWaitingTime({ people, full, half, light }) {
  return request(RECALCULATE_PATH, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      people_count: people,
      trolley_count: full + half + light,
      full_trolleys: full, half_trolleys: half, light_trolleys: light,
    }),
  });
}
