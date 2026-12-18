import { setLanguage } from '../src/i18n.js';

// Component tests assert the German source texts unless a test switches the language itself.
setLanguage('de', false);

// The consistency tests read every candidate detail synchronously (about 10,000 files). Between tests of a file
// Vitest only yields microtasks, so the worker could not answer its own RPC messages for the whole file; after 60 s
// birpc raised "[vitest-worker]: Timeout calling onTaskUpdate" and failed the run although every test passed
// (pipeline stage 2026-12-18). One macrotask turn after each test lets the RPC replies through.
afterEach(() => new Promise((resolve) => setImmediate(resolve)));
