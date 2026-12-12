export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: '#0D9488',
        model: '#2563EB',
        actual: '#94A3B8',
        sidebar: '#0F172A',
        canvas: '#F8FAFC',
      },
      boxShadow: {
        card: '0 1px 2px 0 rgba(15, 23, 42, 0.04)',
      },
    },
  },
  plugins: [],
};
