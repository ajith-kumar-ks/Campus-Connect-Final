import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The FastAPI CORS list only allows http://localhost:5173 and http://127.0.0.1:5173,
// so strictPort makes Vite fail loudly instead of silently hopping to another port.
export default defineConfig({
  plugins: [react()],
  // /api is proxied to the local FastAPI app, mirroring what nginx does in Docker,
  // so the default API base ('/api/v1') works in `npm run dev` without a frontend/.env.
  server: {
    port: 5173,
    strictPort: true,
    proxy: { '/api': 'http://localhost:8000' },
  },
  preview: { port: 5173, strictPort: true },
});
