import { defineConfig } from 'vite';
export default defineConfig({ build: { lib: { entry: 'src/wucht.js', formats: ['iife'], name: 'WUCHTMOD', fileName: () => 'wucht.js' }, outDir: 'dist', target: 'es2020', minify: true, assetsInlineLimit: 1e9, chunkSizeWarningLimit: 9000 } });
