import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    host: true, // 같은 Wi-Fi의 휴대폰 등 다른 기기에서 PC의 IP로 접속할 수 있게 0.0.0.0에 바인딩
    proxy: {
      '^/(accounts|assets)/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
      },
      '/media': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    },
  },
})
