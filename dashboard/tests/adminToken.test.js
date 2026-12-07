import { webcrypto } from 'node:crypto';
import { describe, expect, it } from 'vitest';
import { openToken, sealToken } from '../src/logic/adminAuth.js';

describe('GitHub token sealed with the admin login', () => {
  it('opens only with the right admin login', async () => {
    const sealed = await sealToken('github_pat_example', 'Admin', 'a-long-password-123', '00112233445566778899aabbccddeeff', new Uint8Array(12), 1000, webcrypto.subtle);
    expect(sealed.data).not.toContain('github_pat');
    expect(await openToken(sealed, 'admin', 'a-long-password-123', webcrypto.subtle)).toBe('github_pat_example');
    expect(await openToken(sealed, 'admin', 'wrong-password', webcrypto.subtle)).toBeNull();
    expect(await openToken(null, 'admin', 'x', webcrypto.subtle)).toBeNull();
  });
});
