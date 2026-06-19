/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0A0D10",
        panel: "#11161B",
        panel2: "#161C23",
        line: "#232B33",
        muted: "#6B7684",
        text: "#E7EAEE",
        gold: "#D9A441",
        gain: "#3FBF7F",
        loss: "#E5484D",
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
        body: ["Inter", "sans-serif"],
      },
    },
  },
  plugins: [],
};
