// One-time setup for the manual tiles: encrypts a GitHub token with the admin login and writes
// src/adminToken.js. Run locally: npm run admin-token
// Token: GitHub -> Settings -> Developer settings -> Fine-grained tokens, repository CitizenSky/kwarves only,
// permission "Contents: Read and write". The plain token is never stored.
import { randomBytes, webcrypto } from 'node:crypto';
import { writeFile } from 'node:fs/promises';
import { createInterface } from 'node:readline';
import { ADMIN_CREDENTIAL } from '../src/adminCredential.js';
import { sealToken, verifyAdminLogin } from '../src/logic/adminAuth.js';

const rl = createInterface({ input: process.stdin, output: process.stdout, terminal: true });
const ask = (question, hidden = false) => new Promise((resolve) => {
  if (hidden) rl._writeToOutput = (text) => { if (!text.includes(question)) rl.output.write('*'); else rl.output.write(text); };
  rl.question(question, (answer) => { rl._writeToOutput = (text) => rl.output.write(text); resolve(answer); });
});

const user = (await ask('Admin-Benutzername: ')).trim();
const password = await ask('Admin-Passwort: ', true);
process.stdout.write('\n');
if (!(await verifyAdminLogin(user, password, ADMIN_CREDENTIAL, webcrypto.subtle))) {
  console.error('Admin-Login stimmt nicht mit src/adminCredential.js überein.');
  process.exit(1);
}
const token = (await ask('GitHub-Zugangsschlüssel (github_pat_...): ', true)).trim();
process.stdout.write('\n');
rl.close();
if (!/^(github_pat_|ghp_)/.test(token)) {
  console.error('Das sieht nicht wie ein GitHub-Zugangsschlüssel aus.');
  process.exit(1);
}
const sealed = await sealToken(token, user, password, randomBytes(16).toString('hex'), new Uint8Array(randomBytes(12)), undefined, webcrypto.subtle);
await writeFile(new URL('../src/adminToken.js', import.meta.url), `// GitHub token for saving the manual tiles, encrypted with the admin login (see logic/adminAuth.js).
// Set it locally with:  npm run admin-token   (the token itself is never written in plain text).
export const ADMIN_GITHUB_TOKEN = ${JSON.stringify(sealed)};
`);
console.log('Gespeichert in src/adminToken.js (verschlüsselt). Jetzt committen und pushen; danach reicht die Admin-Anmeldung.');
