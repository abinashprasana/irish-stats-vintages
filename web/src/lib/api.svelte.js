// The API on Render sleeps when idle. The first request can take about a minute,
// so requests retry and the page shows that the archive is waking.
const BASE = (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

export const connection = $state({ waking: false, failed: null });

export const docsUrl = `${BASE}/docs`;

const cache = new Map();
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const retryable = (status) => status === 502 || status === 503 || status === 504;

async function load(path, attempts, wait) {
  for (let attempt = 1; ; attempt++) {
    const slow = setTimeout(() => (connection.waking = true), 2500);
    try {
      const response = await fetch(BASE + path, { signal: AbortSignal.timeout(30_000) });
      if (response.ok) {
        connection.waking = false;
        connection.failed = null;
        return await response.json();
      }
      const body = await response.json().catch(() => ({}));
      if (!retryable(response.status) || attempt === attempts) {
        throw new Error(body.detail ?? `The archive answered ${response.status}.`);
      }
    } catch (error) {
      if (attempt === attempts || error.name === "Error") {
        connection.waking = false;
        connection.failed = error.message ?? "The archive could not be reached.";
        throw error;
      }
      connection.waking = true;
    } finally {
      clearTimeout(slow);
    }
    await pause(wait);
  }
}

// One request per path, shared by every part of the page that needs it. A request that finally
// fails is reported once through `connection.failed`; callers simply never receive an answer.
export function get(path, { attempts = 8, wait = 8000 } = {}) {
  if (!cache.has(path)) {
    const request = load(path, attempts, wait).catch(() => {
      cache.delete(path);
      return new Promise(() => {});
    });
    cache.set(path, request);
  }
  return cache.get(path);
}
