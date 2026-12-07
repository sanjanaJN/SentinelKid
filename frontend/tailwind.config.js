/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bg: {
          base: '#0A0D16',
          raised: '#101524',
          card: '#151B2E',
        },
        border: {
          subtle: '#232B42',
        },
        maroon: {
          900: '#2A0F1A',
          700: '#4A1626',
          500: '#7A2238',
        },
        accent: {
          DEFAULT: '#E5566D',
          hover: '#F0707F',
        },
        violet: {
          brand: '#8B7CF6',
        },
        ink: {
          primary: '#ECEEF5',
          secondary: '#A3AAC2',
          muted: '#6B7391',
        },
        status: {
          active: '#3DDC97',
          limited: '#F5B942',
          offline: '#FF4D4D',
        },
        risk: {
          low: '#E8C26A',
          high: '#F08A4B',
          critical: '#E5484D',
          extreme: '#B3123A',
        },
        child: {
          base: '#0F1629',
          raised: '#141D35',
          card: '#19223B',
          border: '#2B385C',
          warm: '#F2C166',
        },
      },
      fontFamily: {
        display: ['"Fraunces"', 'Georgia', 'serif'],
        sans: ['"DM Sans"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      borderRadius: {
        panel: '14px',
        pill: '9999px',
      },
      boxShadow: {
        card: '0 10px 30px -12px rgba(4, 6, 12, 0.7)',
        shield: '0 0 60px -12px rgba(122, 34, 56, 0.45)',
      },
      animation: {
        'pulse-slow': 'pulse 2.6s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
    },
  },
  plugins: [],
};
