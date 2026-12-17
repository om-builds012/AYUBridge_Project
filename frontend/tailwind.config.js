/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#07172A',
          900: '#0B233E',
          800: '#123357',
          700: '#1C4875',
        },
        teal: {
          50: '#EFF9F8',
          100: '#D6F0ED',
          200: '#AEE1DB',
          400: '#49B5AA',
          500: '#1D8A7B',
          600: '#147266',
          700: '#0F5B52',
        },
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
        serif: ['"Source Serif 4"', 'Georgia', 'serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
};
