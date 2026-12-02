export const ADMIN_HASH_ITERATIONS = 210000;

const hex = (buffer) => [...new Uint8Array(buffer)].map((b) => b.toString(16).padStart(2, "0")).join("");
const bytes = (text) => new TextEncoder().encode(text);
const fromHex = (value) => new Uint8Array(value.match(/../g).map((h) => parseInt(h, 16)));

// Typing on phones and copying from chats changes characters: en/em dashes instead of "-", extra spaces,
// a capitalised or lower-case user name. Both sides are normalised the same way before hashing.
export function normalizeAdminInput(user, password) {
  const dashes = (value) => String(value ?? "").replace(/[\u2010-\u2015\u2212]/g, "-").normalize("NFC").trim();
  return [dashes(user).toLowerCase(), dashes(password)];
}

export async function hashAdminCredential(user, password, saltHex, iterations = ADMIN_HASH_ITERATIONS, subtle = globalThis.crypto?.subtle) {
  if (!subtle) throw new Error("WebCrypto not available");
  const [normalizedUser, normalizedPassword] = normalizeAdminInput(user, password);
  const key = await subtle.importKey("raw", bytes(`${normalizedUser}:${normalizedPassword}`), "PBKDF2", false, ["deriveBits"]);
  const bits = await subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: fromHex(saltHex), iterations }, key, 256);
  return hex(bits);
}

// Constant-time comparison of two hex strings.
function equalHex(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i += 1) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

export function adminLoginConfigured(credential) {
  return Boolean(credential && credential.salt && credential.hash);
}

export async function verifyAdminLogin(user, password, credential, subtle) {
  if (!adminLoginConfigured(credential)) return false;
  const hash = await hashAdminCredential(user, password, credential.salt, credential.iterations || ADMIN_HASH_ITERATIONS, subtle);
  return equalHex(hash, credential.hash);
}
