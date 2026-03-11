/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      // 颜色定义已移至 src/index.css 的 @theme 块
      // 保持此文件为最小化配置
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
}
