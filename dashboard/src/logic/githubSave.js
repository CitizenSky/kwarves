// Saves the manual tiles straight into the repository through the GitHub API (commit on main; the deploy
// publishes it a few minutes later). Needs a fine-grained GitHub token with "Contents: read and write" on
// CitizenSky/kwarves that only the owner keeps in their own browser (localStorage). Without the token nobody
// can change anything: visitors only read the published file.
const TOKEN_KEY = "kwarves_github_token_v1";
const REPO = "CitizenSky/kwarves";
const FILE = "dashboard/data/manual-tiles.json";
const API = `https://api.github.com/repos/${REPO}/contents/${FILE}`;

const SESSION_KEY = "kwarves_github_token_session_v1"; // decrypted after the admin login, this tab only

export function githubToken() {
  try { return sessionStorage.getItem(SESSION_KEY) || localStorage.getItem(TOKEN_KEY) || ""; } catch { return ""; }
}
export function setSessionGithubToken(token) {
  try { token ? sessionStorage.setItem(SESSION_KEY, token) : sessionStorage.removeItem(SESSION_KEY); } catch { /* private mode */ }
}
export function setGithubToken(token) {
  try { token ? localStorage.setItem(TOKEN_KEY, token.trim()) : localStorage.removeItem(TOKEN_KEY); } catch { /* private mode */ }
}

const toBase64 = (text) => { const bytes = new TextEncoder().encode(text); let s = ""; bytes.forEach((b) => { s += String.fromCharCode(b); }); return btoa(s); };
const fromBase64 = (b64) => new TextDecoder().decode(Uint8Array.from(atob(b64.replace(/\n/g, "")), (c) => c.charCodeAt(0)));

async function call(url, options = {}) {
  // no-store: Safari otherwise reuses an old GET response, and the stale file version makes GitHub answer 409
  const response = await fetch(url, { cache: "no-store", ...options, headers: { Accept: "application/vnd.github+json", Authorization: `Bearer ${githubToken()}`, "X-GitHub-Api-Version": "2022-11-28", ...(options.headers || {}) } });
  if (!response.ok) {
    const error = new Error(`GitHub ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return response.json();
}

// Reads the current file, applies the change and commits it; retries up to three times on a conflict (409).
export async function saveManualTile(tic, tileId) {
  for (let attempt = 0; attempt < 4; attempt += 1) {
    const current = await call(`${API}?ref=main&t=${Date.now()}`);
    const payload = JSON.parse(fromBase64(current.content));
    payload.assignments = payload.assignments || {};
    if (tileId) payload.assignments[String(tic)] = tileId; else delete payload.assignments[String(tic)];
    payload.updatedAt = new Date().toISOString();
    try {
      await call(API, { method: "PUT", body: JSON.stringify({
        message: `Manual tile: TIC ${tic} -> ${tileId || "none"}`, branch: "main", sha: current.sha,
        content: toBase64(JSON.stringify(payload, null, 1) + "\n") }) });
      return;
    } catch (error) {
      if (error.status !== 409 || attempt === 3) throw error;
      await new Promise((resolve) => setTimeout(resolve, 1500 * (attempt + 1)));  // someone saved in between
    }
  }
}
