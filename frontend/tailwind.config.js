/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        panel: '#101820',
        ink: '#d8e1ea',
        muted: '#94a3b8',
        line: '#334155',
        accent: '#22d3ee',
        command: '#34d399',
        warning: '#f59e0b',
      },
    },
  },
  plugins: [],
};
