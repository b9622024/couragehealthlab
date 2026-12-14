# Courage Health Lab｜官網獨立維護：復原基準版

**未完成媒體備份。禁止直接覆蓋正式站，不應連接自動正式部署。**

- 原正式部署：`4F6kNEhDsWpfgfpfBaEiUQsi7dAm`（2026-12-14 台北時間）
- 來源檔案共 306 個；2026-12-14 已恢復 222 個（全部 92 個文字原始檔，77 個圖片、53 個影片分段），84 個待補。
- 保留原有目錄於 `site/`。未修改官網原始檔。
- `manifest.json`：原部署目錄及本地 SHA-256；`missing_files.csv`：缺漏清單。
- 未取得 Muse 外部 IG 自動發布流程、原開發環境/排程、Upstash 資料、Vercel 環境變數內容。請勿假設已恢復這些部分。不得將 API 金鑰提交版本庫。

## 版本管理
初始工作分支為 `recovery-baseline`，可在私人倉庫進行維護，不連正式 Vercel 專案。先取得 Vercel 專案讀取授權或原始素材，補齊缺漏，再驗收預覽環境。正式上線前需使用者另行確認。

## 離線驗收
```sh
python3 tools/check_recovery.py --allow-incomplete --verify-baseline
python3 tools/check_recovery.py
```
第一個指令允許列出缺漏、驗證既有檔案未變更；第二個預設在缺檔時回傳非零狀態。全部素材補齊仍須進行網站端到端測試 (含圖片、影片、URL 路由) 與外部服務驗證，不代表可直接上線。

## 既有功能查核
- 文章列表 HTML 本身包含完整卡片；`assets/articles.js` 對既有卡片搜尋、分類與分批顯示。無 JavaScript 時仍可讀取文章連結，毋須為載入更多功能貿然重寫。
- `assets/analytics.js` 已存在 GA4、Meta Pixel 和 LINE／測驗／技能包點擊追蹤。測試時應封鎖追蹤與避免把測試流量混入正式報表。
- `vercel.json` 有 LINE、測驗、技能包轉址和 about/learn rewrite。保留原 URL。
- 已有 sitemap.xml、robots.txt、llms.txt、結構化資料；後續根據 Search Console 實際資料驗證，而非當成缺失。
