# 每日 NBA 賽事預測（公開分享版）
公開 GitHub Pages App，不用登入，手機/平板/電腦可用，同一連結每日更新。
資料：data/predictions.json（每日 17:00/23:00 版（2026-12-30 起最終版推遲一小時至 23:00 鎖定，下注截止仍 24:00）匯出覆寫後 push，Actions 自動部署；匯出前跑 scripts/check_quality.py）。
即時比分：前端每 60 秒抓 ESPN 公開比分，Actions 每 15 分鐘跑 scripts/update_live.py 寫 data/live.json 作備份。
下注紀錄：只存在使用者自己裝置的瀏覽器 localStorage，不上傳、不進 predictions.json；朋友與 Ray 各記各的。
