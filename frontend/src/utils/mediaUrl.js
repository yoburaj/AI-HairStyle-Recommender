const BACKEND_URL = (import.meta.env.VITE_BACKEND_URL || "").replace(/\/+$/, "");

export function resolveMediaUrl(url) {
  if (!url) return "";
  if (url.startsWith("/media/")) {
    return BACKEND_URL ? `${BACKEND_URL}${url}` : url;
  }
  const localMatch = url.match(/^https?:\/\/(?:localhost|127\.0\.0\.1)(?::\d+)?(\/media\/.+)$/);
  if (localMatch && BACKEND_URL) {
    return `${BACKEND_URL}${localMatch[1]}`;
  }
  return url;
}
