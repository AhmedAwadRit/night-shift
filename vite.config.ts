import { defineConfig } from 'vitest/config';

// Relative base so the same build works at the domain root, under
// /night-shift/ on GitHub Pages, or opened from any sub-folder.
export default defineConfig({
  base: './',
  build: {
    target: 'es2022',
    chunkSizeWarningLimit: 900,
    rolldownOptions: {
      output: {
        manualChunks: (id: string) => (id.includes('node_modules/three') ? 'three' : undefined),
      },
    },
  },
  server: { port: 5188, strictPort: false },
  test: { include: ['tests/**/*.test.ts'] },
});
