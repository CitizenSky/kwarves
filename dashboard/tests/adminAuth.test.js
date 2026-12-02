import { describe, expect, it } from 'vitest';
import { webcrypto } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { adminLoginConfigured, hashAdminCredential, verifyAdminLogin } from '../src/logic/adminAuth.js';
import { ADMIN_CREDENTIAL } from '../src/adminCredential.js';

const subtle = webcrypto.subtle;
const salt = '00112233445566778899aabbccddeeff';

describe('admin login', () => {
  it('verifies against a salted PBKDF2 hash, never a plain password', async () => {
    const hash = await hashAdminCredential('admin', 'correct horse battery staple', salt, 1000, subtle);
    const credential = { salt, iterations: 1000, hash };
    expect(await verifyAdminLogin('admin', 'correct horse battery staple', credential, subtle)).toBe(true);
    expect(await verifyAdminLogin('admin', 'wrong password', credential, subtle)).toBe(false);
    expect(await verifyAdminLogin('other', 'correct horse battery staple', credential, subtle)).toBe(false);
  });

  it('is disabled without a configured credential', async () => {
    expect(adminLoginConfigured(null)).toBe(false);
    expect(await verifyAdminLogin('a', 'b', null, subtle)).toBe(false);
  });

  it('keeps no plain-text password in the sources', () => {
    // the retired password, spelled indirectly so that this test file does not contain it either
    const retired = String.fromCharCode(115, 116, 97, 114, 102, 105, 101, 108, 100);
    for (const file of ['../src/state.js', '../src/main.js', '../src/adminCredential.js', '../index.html']) {
      const source = readFileSync(new URL(file, import.meta.url), 'utf8');
      expect(source).not.toMatch(/ADMIN_PASSWORD/);
      expect(source).not.toContain(retired);
    }
    if (ADMIN_CREDENTIAL) expect(Object.keys(ADMIN_CREDENTIAL).sort()).toEqual(['hash', 'iterations', 'salt']);
  });
});

describe('admin input normalisation', () => {
  it('accepts dashes, spaces and user-name case that phones and chats change', async () => {
    const hash = await hashAdminCredential('Koni', 'Zenit-Nova-1', salt, 1000, subtle);
    const credential = { salt, iterations: 1000, hash };
    for (const [user, password] of [['koni', 'Zenit–Nova—1'], [' KONI ', ' Zenit-Nova-1 '], ['Koni', 'Zenit−Nova-1']]) {
      expect(await verifyAdminLogin(user, password, credential, subtle)).toBe(true);
    }
    expect(await verifyAdminLogin('Koni', 'zenit-nova-1', credential, subtle)).toBe(false);
  });
});
