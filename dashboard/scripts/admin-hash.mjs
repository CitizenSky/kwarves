// Prints the ADMIN_CREDENTIAL line for src/adminCredential.js. Run locally: npm run admin-hash
// The password is read from the terminal and never written to disk.
import { randomBytes, webcrypto } from 'node:crypto';
import { createInterface } from 'node:readline';
import { ADMIN_HASH_ITERATIONS, hashAdminCredential } from '../src/logic/adminAuth.js';

const rl = createInterface({ input: process.stdin, output: process.stdout, terminal: true });
const ask = (question, hidden = false) => new Promise((resolve) => {
  if (hidden) {
    rl._writeToOutput = (text) => { if (!text.includes(question)) rl.output.write('*'); else rl.output.write(text); };
  }
  rl.question(question, (answer) => { rl._writeToOutput = (text) => rl.output.write(text); resolve(answer); });
});

const user = (await ask('Admin-Benutzername: ')).trim();
const password = await ask('Neues Passwort (mind. 16 Zeichen): ', true);
process.stdout.write('\n');
rl.close();
if (!user || password.length < 16) {
  console.error('Benutzername fehlt oder Passwort kürzer als 16 Zeichen.');
  process.exit(1);
}
const salt = randomBytes(16).toString('hex');
const hash = await hashAdminCredential(user, password, salt, ADMIN_HASH_ITERATIONS, webcrypto.subtle);
console.log('\nIn src/adminCredential.js eintragen:\n');
console.log(`export const ADMIN_CREDENTIAL = { salt: "${salt}", iterations: ${ADMIN_HASH_ITERATIONS}, hash: "${hash}" };`);
