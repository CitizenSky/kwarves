import { defineConfig } from 'vite';

export default defineConfig({
  root: '.',
  base: './',
  publicDir: 'data',
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    rollupOptions: {
      // second page: experimental HZ Deep Search, separate from the production dashboard
      input: { main: 'index.html', hzDeep: 'hz-deep-search.html' }
    }
  },
  test: {
    globals: true,
    environment: 'node'
  }
});
