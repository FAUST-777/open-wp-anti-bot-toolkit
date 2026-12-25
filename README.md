# wp-anti-bot-toolkit

> WordPress / Forminator 防機器人 + 資料庫自動匯出 + 監控警示工具集

## 🎯 用途

公司 WordPress 官網（含 Forminator 表單）長期被機器人灌資料，要：
1. **擋機器人**（reCAPTCHA + 行為驗證 + 黑名單）
2. **定期把訂單資料庫匯出**（給 KOL 月結用）
3. **監控**（沒資料 / VPN 沒連 / 機器人爆量時 alert）

## 🗂️ 結構

```
wp-anti-bot-toolkit/
├── forminator-anti-spam/        # Forminator 表單防爬
│   ├── forminator-anti-spam-code.php       ⭐ 主 PHP 程式
│   ├── filter-error-spacing-*.html/.css    # 錯誤提示 UI 修補
│   ├── 官網免費諮詢名單-完整腳本.js          # 前端腳本
│   ├── Forminator防機器人快速檢查清單.md
│   ├── Forminator防機器人解決方案.md         ⭐ 主說明文件
│   └── Forminator防機器人監控方法.md
├── data-export-automation/      # 訂單資料庫定期匯出
│   ├── db_export_automation.py             ⭐ 主匯出腳本
│   ├── classify_products.py                # 匯出後分類
│   ├── merge_monthly_csv.py                # 月度檔案合併
│   ├── check_vpn.py                        # 跑前先檢查 VPN
│   ├── db_config_example.json              # 設定範本（不含真密碼）
│   ├── requirements.txt
│   ├── setup_scheduler.sh
│   ├── manage_scheduler.sh
│   └── Python腳本設定步驟.md / 快速開始指南.md / ...
├── monitoring/                   # Apps Script 監控
│   ├── Google_Apps_Script監控與警示.md
│   └── Google_Sheets自動化方案_企業環境.md
└── docs/                         # 通用文件
    ├── DBeaver 分批匯出 / 記憶體設定
    └── SQL 時間區間篩選建議
```

## 🚀 快速開始

### Part 1: Forminator 防爬

1. 把 `forminator-anti-spam/forminator-anti-spam-code.php` 內容貼進 WordPress 的子主題 `functions.php`
2. 把 `filter-error-spacing-fix.css` 內容貼進 Customizer → Additional CSS
3. （選擇性）加 Google reCAPTCHA V3：在 Forminator 表單設定中綁定 site key

### Part 2: 訂單資料庫定期匯出

```bash
cd data-export-automation/
cp db_config_example.json db_config.json
# 編輯 db_config.json 填上真實 host/user/password (這檔 已加進 .gitignore)

pip install -r requirements.txt

# 手動跑一次
python check_vpn.py        # 先確認 VPN 通
python db_export_automation.py

# 設定排程
chmod +x setup_scheduler.sh
./setup_scheduler.sh
```

## ⚠️ 注意

- `db_config.json` **絕對不要 commit**（.gitignore 已排除）
- 跑 `db_export_automation.py` 需要 VPN 連到內網
- 機器人變多時要重新 tune reCAPTCHA threshold

## 📜 開發歷程

- Forminator 起初被刷 1000+ 假名單一天
- 嘗試過：honeypot / time delay / IP rate limit / reCAPTCHA V2 / V3
- 最後混用「reCAPTCHA V3 + 自訂行為偵測 + 黑名單關鍵字」
- 同時補上資料庫匯出自動化，把 DB 撈出來給 KOL 月結用

完整開發歷程 → 看 [HISTORY.md](./HISTORY.md)

## 🔗 相關專案

- [`wordpress-plugins-collection`](https://github.com/FAUST-777/wordpress-plugins-collection) — 其他 WP 外掛
- [`sql-data-extraction-tools`](https://github.com/FAUST-777/sql-data-extraction-tools) — DB 撈完之後的 SQL 處理
- [`n8n-marketing-workflows`](https://github.com/FAUST-777/n8n-marketing-workflows) — 可以把這些 script 整合到 n8n
