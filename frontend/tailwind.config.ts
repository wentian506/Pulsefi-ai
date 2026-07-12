import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        primary: "#0B6E4F",
        secondary: "#1ABC9C",
        accent: "#F39C12",
        danger: "#F0435A",
        bg: "#070B0D",
        ink: "#EEF5F3",
        inkDim: "#93A6A1",
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      borderRadius: { xl2: "18px" },
    },
  },
  plugins: [],
};
export default config;
