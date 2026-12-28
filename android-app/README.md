# 每日 NBA 賽事預測 — Android App（Capacitor）

用 Capacitor 把公開版 PWA（https://peachray.github.io/nba-predictions-pwa/）包成 Android App。
功能保留：每場下誰贏、勝率/信心/風險、翻盤候選、最佳排名、完整分析摺疊、
下注功能（只存自己手機 localStorage，互不干擾）、下注紀錄、即時比分。

預測資料：App 開啟時先抓線上最新版 predictions.json（每日 17:00/22:00 版自動更新），
抓不到才用內建備份；即時比分每 60 秒抓 ESPN。所以 App 不用每天重新打包。

## 在 Antigravity 開啟執行

前置：電腦需裝 Node.js 18+、Android Studio（含 Android SDK 與 JDK 17+）。

1. 用 Antigravity 開啟這個資料夾（nba-android）。
2. 開終端機執行：
   ```
   npm install
   npx cap sync android
   ```
   （若 android/ 資料夾不存在，先執行 `npx cap add android` 再 sync。）
3. 開啟 Android 原生專案：
   ```
   npx cap open android
   ```
   會用 Android Studio 開啟 android/ 專案。
4. 手機開啟 USB 偵錯並連接電腦，或開模擬器，在 Android Studio 按 ▶ Run 即可裝到手機試用。

## 打包 APK 分享給朋友

在 Android Studio：Build → Build App Bundle(s) / APK(s) → Build APK(s)，
產出的 APK 在 `android/app/build/outputs/apk/debug/`（debug 版可直接安裝分享）。
正式上架 Google Play 需用 Generate Signed App Bundle 簽名打包 AAB。

## 改版更新網頁內容

網頁內容在 `www/`（index.html 等）。改完執行 `npx cap sync android` 再重新 Run/打包。
每日預測不用改版，App 會自動抓線上最新版。

## 注意

- appId：io.github.peachray.nbapredictions（capacitor.config.ts）
- 下注紀錄存在各手機本機，解除安裝會消失；朋友裝朋友的、自己裝自己的，互不干擾。
- 需要網路權限抓即時比分與最新預測（Capacitor 預設已含 INTERNET 權限）。
