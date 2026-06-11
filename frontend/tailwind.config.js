/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx}", "./public/index.html"],
  theme: {
    extend: {
      colors: {
        ink: "#111827",
        muted: "#6B7280",
        accent: "#2563EB",
        accent2: "#60A5FA",
        success: "#10B981",
        warning: "#F59E0B",
        line: "#E5E7EB",
      },
      fontFamily: {
        display: ['"Plus Jakarta Sans"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        sans: ['"Plus Jakarta Sans"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        soft: "0 1px 2px rgba(17,24,39,0.04), 0 8px 24px rgba(17,24,39,0.06)",
        glass: "0 8px 32px rgba(17,24,39,0.08)",
      },
    },
  },
  plugins: [],
};
