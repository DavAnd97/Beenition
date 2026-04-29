import type { Config } from 'tailwindcss';

export default {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        background: 'var(--background)',
        foreground: 'var(--foreground)',
        beenition: {
          dark_blue: '#07042E',
          white: '#FFFFFF',
          light_gray: '#F2F2F2',

          blue: '#090446',

          yellow: '#FFC800',
          gray: 'rgba(109,109,109,1)',
          black: '#000000',
          green: '#023618',
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
