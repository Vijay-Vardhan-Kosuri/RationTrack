/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        gov: {
          navy: "#162d4c",
          slate: "#1e3a5f",
          accent: "#0f766e",
          border: "#cbd5e1",
        },
      },
    },
  },
  plugins: [],
};
