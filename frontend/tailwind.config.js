/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#3182f6', // Toss Blue
          dark: '#1b64da',
          light: '#e8f3ff',
        },
        gray: {
          50: '#f9fafb',
          100: '#f2f4f6',
          200: '#e5e8eb',
          300: '#d1d6db',
          400: '#b0b8c1',
          500: '#8b95a1',
          600: '#6b7684',
          700: '#4e5968',
          800: '#333d4b',
          900: '#191f28',
        }
      },
      borderRadius: {
        'toss': '1.25rem',
      },
      boxShadow: {
        'toss': '0 2px 4px rgba(0,0,0,0.02), 0 1px 0 rgba(0,0,0,0.02)',
        'toss-lg': '0 8px 16px rgba(0,0,0,0.04), 0 2px 4px rgba(0,0,0,0.04)',
      }
    },
  },
  plugins: [],
}
