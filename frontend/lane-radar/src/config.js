// All API configuration lives here, separate from UI components.
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
export const ANALYZE_PATH = import.meta.env.VITE_ANALYZE_PATH || "/analyze";
export const RECALCULATE_PATH = import.meta.env.VITE_RECALCULATE_PATH || "/recalculate";
export const ACCEPTED_TYPES = ["image/jpeg", "image/png"];
export const MAX_FILE_MB = 10;
