import { copyFile, cp, mkdir, readFile, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';

const sourceIndex = new URL('../index.src.html', import.meta.url);
const pagesIndex = new URL('../index.html', import.meta.url);
const distCandidateSummary = new URL('../dist/candidates-summary.json', import.meta.url);
const distCandidateDetails = new URL('../dist/candidate-details', import.meta.url);
const distNotifications = new URL('../dist/dashboard-notifications.js', import.meta.url);

const originalIndex = await readFile(pagesIndex, 'utf8');

function run(command, args) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { stdio: 'inherit' });
    child.on('error', reject);
    child.on('exit', (code) => {
      if (code === 0) {
        resolve();
        return;
      }
      reject(new Error(`${command} ${args.join(' ')} failed with exit code ${code}`));
    });
  });
}

try {
  const devIndex = await readFile(sourceIndex, 'utf8');
  await writeFile(pagesIndex, devIndex);
  await run('vite', ['build']);
  await mkdir(new URL('../dist', import.meta.url), { recursive: true });
  await copyFile(new URL('../candidates-summary.json', import.meta.url), distCandidateSummary);
  await cp(new URL('../candidate-details', import.meta.url), distCandidateDetails, { recursive: true });
  await copyFile(new URL('../dashboard-notifications.js', import.meta.url), distNotifications);
  for (const file of ['hz-followup-summary.csv', 'hz-followup-run.json', 'hz-deep-summary.csv', 'hz-deep-run.json', 'gaia-astrometry-summary.csv', 'gaia-astrometry-run.json', 'gaia-companion-summary.csv', 'gaia-companion-run.json', 'matrix-calibration-audit.json', 'matrix-calibration-audit.csv']) {
    await copyFile(new URL(`../${file}`, import.meta.url), new URL(`../dist/${file}`, import.meta.url));
  }
  await copyFile(new URL('../../special/docs/confirmed_matrix_audit.md', import.meta.url), new URL('../dist/matrix-calibration-audit.md', import.meta.url));
  for (const file of ['quality-control-latest.json', 'reassessment-v3-run.json', 'native-lightcurves.json', 'survey-detections.json', 'survey-completeness.json']) {
    await copyFile(new URL(`../${file}`, import.meta.url), new URL(`../dist/${file}`, import.meta.url));
  }
} finally {
  await writeFile(pagesIndex, originalIndex);
}
