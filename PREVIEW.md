# 獨立 QA 測試環境（preview-staging）
此分支永不直接部署到 couragehealthlab.com，也不要合併到上線分支。原始 site/ 保持完全不變；tools/build_preview.py 輸出 preview-dist/（不提交版本庫）。
- 暫停正式 GA4／Meta Pixel 與 LINE／測驗 CTA，維持其餘站內導航與查核來源。
- 加入預覽標示及 noindex，根目錄 Vercel 設定提供 noindex HTTP header；正式網站的 sitemap、canonical 原始碼保留不動。
- 84 個未取回的媒體：缺圖採明確標記的預覽替代圖，缺段影片暫不播放。這不是媒體復原或正式版。
- 不使用現有正式專案的資料庫、環境變數或外部同步排程。
- 正式站部署仍需補齊原始檔案、驗證同步流程，並另行取得使用者同意。

## 驗收（2026-12-14）
本地生成 85 個 HTML 頁面（包含原有 84 頁及 1 個轉換防護頁）。靜態檢查 13 項全部通過，見 PREVIEW_QA.json；JavaScript 語法檢查通過。互動測試腳本 tools/test_preview.py 已建立，惟此執行環境 Chromium 二進位檔缺失，未能執行手機版真實瀏覽器測試。缺漏素材須繼續補齊；影片實際播放未驗證。

本地驗收：python tools/build_preview.py，再執行 python tools/check_preview_static.py；安裝 Chromium/Playwright 後執行 python tools/test_preview.py。勿部署正式環境。
