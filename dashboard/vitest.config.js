import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    globals: true,
    environment: 'node',
    include: ['tests/**/*.test.js'],
    setupFiles: ['tests/setup.js'],
    // the consistency tests read every candidate detail (3000+ files): the default 5 s per test is too short
    testTimeout: 120000
  }
});
