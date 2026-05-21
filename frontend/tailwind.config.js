/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        dark: {
          900: '#0a0a0f',
          800: '#111118',
          700: '#1a1a27',
          600: '#242438',
          500: '#2e2e4a',
        },
        accent: {
          purple: '#7c3aed',
          blue:   '#3b82f6',
          cyan:   '#06b6d4',
          green:  '#10b981',
          red:    '#ef4444',
          amber:  '#f59e0b',
        },
      },
    },
  },
  plugins: [],
}
