import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { viteSingleFile } from 'vite-plugin-singlefile';

// One self-contained index.html: the iOS shell and the web build share it.
export default defineConfig(({ mode }) => ({
  plugins: [react(), viteSingleFile()],
  assetsInclude: ['**/*.glb'],
  define: { __BOT__: JSON.stringify(mode !== 'production') },
  build: { target: 'es2022', assetsInlineLimit: 100_000_000, chunkSizeWarningLimit: 20_000, outDir: mode === 'bot' ? 'dist-bot' : 'dist' },
}));
