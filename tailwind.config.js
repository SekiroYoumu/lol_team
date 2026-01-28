/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{html,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: '#1E3A8A', // Blue
        secondary: '#EF4444', // Red
        neutral: '#6B7280', // Gray
        success: '#10B981' // Green
      }
    },
  },
  plugins: [],
  corePlugins: {
    preflight: false
  }
}