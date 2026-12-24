// 颜色、间距、字号全部沿用 Stitch 稿的设定。改完 HTML 或 JS 里的 class 后重新生成 css/site.css，命令见 README。
const path = require("path");
const root = path.join(__dirname, "../..").replace(/\\/g, "/");
module.exports = {
  content: [root + "/*.html", root + "/js/site.js"],
  theme: {
    extend: {
      colors: {
        "palace-mist": "#F7F4EE", "palace-silk": "#EFECE4", "palace-jade-wash": "#E8ECE9", "palace-card": "#FCFBF8",
        "palace-ink": "#231F1D", "palace-ink-muted": "#635B54", "palace-vermilion": "#9E2A22", "palace-vermilion-soft": "#F5E6E4",
        "palace-gold": "#7A5C28", "palace-gold-line": "#D5C6AA", "palace-jade": "#2F5E5B", "palace-border": "#DDD5C7",
        "light-on-primary": "#FFFFFF",
      },
      borderRadius: { sm: "2px", DEFAULT: "4px", md: "8px", lg: "12px", xl: "16px", full: "9999px" },
      spacing: { "gutter-xs": "4px", "gutter-sm": "8px", "gutter-md": "16px", "gutter-lg": "24px", "gutter-xl": "32px", section: "56px", "page-margin": "20px" },
      fontFamily: {
        display: ['"Noto Serif SC"', '"Noto Serif Rest"', '"Songti SC"', "SimSun", "serif"],
        headline: ['"Noto Serif SC"', '"Noto Serif Rest"', '"Songti SC"', "SimSun", "serif"],
        title: ['"Noto Serif SC"', '"Noto Serif Rest"', '"Songti SC"', "SimSun", "serif"],
        body: ["Alata", '"Noto Sans SC"', '"PingFang SC"', '"Microsoft YaHei"', "sans-serif"],
        label: ["Alata", '"Noto Sans SC"', '"PingFang SC"', '"Microsoft YaHei"', "sans-serif"],
      },
      fontSize: {
        "display-lg": ["52px", { lineHeight: "64px", letterSpacing: "2px", fontWeight: "700" }],
        "display-lg-mobile": ["30px", { lineHeight: "40px", letterSpacing: "0.5px", fontWeight: "700" }],
        "headline-lg": ["30px", { lineHeight: "40px", letterSpacing: "0.5px", fontWeight: "700" }],
        "headline-lg-mobile": ["22px", { lineHeight: "30px", letterSpacing: "0.25px", fontWeight: "700" }],
        "headline-md": ["22px", { lineHeight: "30px", letterSpacing: "0.5px", fontWeight: "600" }],
        "title-lg": ["18px", { lineHeight: "26px", letterSpacing: "0.25px", fontWeight: "600" }],
        "body-lg": ["16px", { lineHeight: "28px", letterSpacing: "0.2px", fontWeight: "400" }],
        "body-md": ["14px", { lineHeight: "22px", letterSpacing: "0.1px", fontWeight: "400" }],
        "label-lg": ["14px", { lineHeight: "20px", letterSpacing: "0.5px", fontWeight: "500" }],
        "label-sm": ["12px", { lineHeight: "16px", letterSpacing: "0.8px", fontWeight: "500" }],
      },
      transitionDuration: { "state-change": "200ms" },
      transitionTimingFunction: { "state-change": "ease-out" },
    },
  },
  plugins: [require("@tailwindcss/forms")],
};
