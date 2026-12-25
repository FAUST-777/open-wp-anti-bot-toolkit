# 開發歷程：wp-anti-bot-toolkit

> 從「每天上千筆假諮詢名單」開始，迭代出 Forminator 防爬 + DB 自動匯出 + 監控的綜合工具集

---

## 📌 一句話總結
WordPress 官網的 Forminator 表單被機器人狂灌假名單（最嚴重時一天 1000+ 筆），同時又要把訂單 DB 定期匯出給 KOL 月結。**先擋爬 → 再修 UI → 再自動化資料匯出 → 最後補上監控**，最終形成一個 4 模組的綜合工具集。

---

## 🎯 最初需求（2026-02）

兩個並行需求：

**A. Forminator 表單被狂刷**
- 公司官網 `example.com` 上的「免費諮詢」表單
- 機器人每天灌 1000+ 筆假名單
- 業務同事被假名單煩死，正名單被淹沒
- 同時表單錯誤訊息 UI 醜（間距太大）

**B. KOL 月結 DB 匯出自動化**
- 每月底要從公司 PostgreSQL 撈訂單資料
- 給財務 + KOL 對帳
- 手動 DBeaver 匯出耗時、易錯
- 公司 DB 要 VPN 才連得到

---

## 🛤️ 防爬演進

### 階段 1: Honeypot 欄位
**做法**：表單裡加一個 CSS 隱藏的 input（人類看不到、機器人會填）
**結果**：擋掉 30% 的笨機器人，但聰明的 bot 會跳過

### 階段 2: Time Delay 偵測
**做法**：偵測填表時間，<3 秒自動丟棄
**結果**：再擋 20%，但有些 bot 會 sleep

### 階段 3: 黑名單關鍵字
**做法**：偵測「fast loan / forex / SEO 服務」這類關鍵字
**結果**：擋掉 SEO 廣告爬蟲，但中文機器人擋不到

### 階段 4: reCAPTCHA V3
**做法**：申請 Google reCAPTCHA V3（**隱形版本**，沒有勾選框）

**踩坑 1**：申請時的 Domain 格式
```
❌ https://example.com    （不能有 protocol）
✅ example.com             （只填 host）
```
錯誤訊息：
```
The following domain is invalid: https://example.com. 
A valid domain requires a host and must not include any protocol, path, port, query or fragment.
```

**踩坑 2**：「reCAPTCHA V3 是不是隱形的？」
- 對：V3 沒有「我不是機器人」勾選框
- 它在背景偷偷算 0~1 的分數
- 我們設定 threshold（建議 0.5）
- 分數低於 threshold 就拒絕

**踩坑 3**：reCAPTCHA Threshold 調太嚴 = 真客人被擋
- 0.7 太嚴：真客人被擋掉 5%
- 0.5 適中：誤殺 <1%, 機器人擋掉 90%
- 0.3 太鬆：機器人又進來

### 階段 5: 多重組合（最終版）
`forminator-anti-spam-code.php` 混合：
1. Honeypot 欄位
2. Time delay (>3 秒)
3. 黑名單關鍵字（自訂）
4. reCAPTCHA V3 (threshold 0.5)
5. IP 短時間頻率限制（同 IP 1 分鐘只能送 1 次）
6. UA 黑名單（curl / python-requests 直接擋）

**結果**：日均假名單從 1000+ → 個位數

### 階段 6: UI 修補
**問題**：Forminator 預設錯誤提示「請填寫此欄位」上下間距太大，視覺很醜

`filter-error-spacing-fix.css`:
```css
.forminator-error-message {
  margin-top: 4px !important;
  margin-bottom: 0 !important;
  padding: 0 !important;
}
```

---

## 🛤️ DB 匯出自動化演進

### 階段 1: 純 Python + psycopg2
`db_export_automation.py` v1：
- 連 PostgreSQL → 跑 SQL → 寫 CSV
- 用 cron 排程
- 出來的檔名：`orders_2026-02.csv`

**問題**：跑到一半 PostgreSQL out of memory（資料太大）

### 階段 2: 分批查詢
SQL 加上 `LIMIT 10000 OFFSET <n>`，分批拉
- 100 萬 row → 100 次查詢
- 每批寫一個 chunk CSV
- 最後 merge

### 階段 3: VPN 前置檢查
**問題**：cron 跑時若 VPN 沒連、會 connection refused

`check_vpn.py`：
- 試 ping 公司內部 server
- 不通 → 結束 / 通知 / 等 30 秒再試

### 階段 4: 月度合併 + 分類
- `merge_monthly_csv.py`: 把 chunk 合併成單一月度檔
- `classify_products.py`: 套用商品分類（接到 sql-data-analysis-models 那邊）

### 階段 5: 排程管理
- `setup_scheduler.sh`: 一鍵設 cron
- `manage_scheduler.sh`: 啟用 / 停用 / 看 log

---

## 🛤️ 監控（後期補）

### Apps Script 監控（`Google_Apps_Script監控與警示.md`）
- 每天檢查 Google Sheet 有沒有新資料
- 沒新資料 → 寄 email + Slack 通知
- 有異常增長（一天 >500 筆）→ 也 alert

### Google Sheets 企業環境注意事項（`Google_Sheets自動化方案_企業環境.md`）
- Workspace admin 限制：Apps Script 預設不能跨 domain
- Service Account 設定方式
- Domain-wide delegation 流程

---

## 💡 關鍵決策回顧

| 時間 | 決策 | 為什麼 |
|---|---|---|
| 2026-02 | 多重組合防爬而非單一方法 | 沒有銀彈，要層層防 |
| 2026-02 | reCAPTCHA V3 而非 V2 | UX 較好（隱形） |
| 2026-02 | DB 分批匯出 | OOM |
| 2026-02 | 加 VPN 檢查 | cron 跑失敗最常見原因 |
| 2026-02 | 監控放 Apps Script 而非 cron | Apps Script 跑在 Google，VPN 不影響 |

---

## 🧯 踩坑 Top 8

1. **reCAPTCHA Domain 不要加 protocol** — `example.com` 不是 `https://example.com`
2. **reCAPTCHA V3 是隱形的** — 不要等使用者勾「我不是機器人」
3. **Threshold 不要設太嚴** — 0.5 是好的折衷
4. **Forminator 預設 hook 順序很重要** — 自訂驗證要 hook 在 `forminator_custom_form_submit_field_validation`
5. **PostgreSQL 大查詢 OOM** — 一定要分批 LIMIT/OFFSET
6. **VPN 沒連 cron 會死寂** — 一定要前置 check
7. **Apps Script 跨 domain 限制** — 企業環境要設 OAuth scope
8. **黑名單關鍵字會誤殺** — 用 regex word boundary，不要單純 contains

---

## 📚 完整對話索引

- reCAPTCHA 設定討論
- IDE 內 Cursor 工作目錄 `WP_Bot/` — 主要開發環境

---

## 🚧 未完成 / 未來想做

- [ ] 自動 IP 黑名單（從攻擊 log 自動加）
- [ ] 改用 hCaptcha（隱私更好）
- [ ] 加 ML 行為偵測（滑鼠軌跡、鍵盤節奏）
- [ ] DB 匯出改成 streaming（不寫整個 CSV 再 merge）
- [ ] 整合到 n8n（取代 cron）
- [ ] 監控加 PagerDuty / OpsGenie
- [ ] 表單填寫行為 dashboard（看 bot vs 真人比例）

---

## 📝 部署 cheatsheet

```bash
# 1. Forminator 防爬部署
cp forminator-anti-spam/forminator-anti-spam-code.php /path/to/wp-content/themes/child-theme/inc/
cp forminator-anti-spam/filter-error-spacing-fix.css /path/to/wp-content/themes/child-theme/

# 2. WordPress 後台啟用 reCAPTCHA V3
# Forminator → Settings → reCAPTCHA → V3 invisible
# Site key & Secret key 從 https://www.google.com/recaptcha/admin 拿

# 3. DB 匯出排程
cd data-export-automation/
cp db_config_example.json db_config.json && nano db_config.json
chmod +x setup_scheduler.sh && ./setup_scheduler.sh

# 4. 監控
# Apps Script → 部署為 trigger，每天執行
```
