/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        obsidian: "#0A0A0A",
        charcoal: "#141414",
        graphite: "#1F1F1F",
        gold: {
          DEFAULT: "#D4AF37",
          light: "#E6C766",
          dark: "#AA8822",
        },
        ivory: "#F8F7F4",
      },
      fontFamily: {
        display: ["Poppins", "system-ui", "sans-serif"],
        heading: ["Poppins", "system-ui", "sans-serif"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
