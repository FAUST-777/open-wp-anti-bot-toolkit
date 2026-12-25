# Python 腳本分批匯出 CSV - 完整設定步驟

## 🎯 功能說明

這個腳本可以：
- ✅ 自動分批匯出大量資料為多個 CSV 檔案
- ✅ **只需執行一次**，自動處理所有批次
- ✅ 避免記憶體不足問題（解決 DBeaver 的 java heap space 錯誤）
- ✅ 支援 MySQL 和 PostgreSQL

---

## 📋 步驟 1：安裝 Python 套件

開啟終端機，執行：

```bash
cd ~/WP_Bot
pip3 install -r requirements.txt
```

這會安裝：
- `pymysql`（MySQL 資料庫連線）
- `psycopg2-binary`（PostgreSQL 資料庫連線）

---

## 📋 步驟 2：設定資料庫連線資訊

### 方式 A：直接修改腳本（簡單快速）

編輯 `db_export_automation.py`，找到以下設定（約第 24-30 行）：

```python
DB_CONFIG = {
    'host': 'localhost',          # 改為您的資料庫主機
    'port': 3306,                  # MySQL 預設 3306，PostgreSQL 是 5432
    'database': 'your_database',   # 改為您的資料庫名稱
    'user': 'your_username',       # 改為您的使用者名稱
    'password': 'your_password'    # 改為您的密碼
}
```

**範例（MySQL）：**
```python
DB_CONFIG = {
    'host': '192.168.1.100',
    'port': 3306,
    'database': 'OP_buy_DB',
    'user': 'myuser',
    'password': 'mypassword'
}
```

### 方式 B：使用環境變數（推薦，更安全）

在終端機執行：

```bash
export DB_TYPE='mysql'              # 或 'postgresql'
export DB_HOST='your_host'
export DB_PORT='3306'               # MySQL 是 3306，PostgreSQL 是 5432
export DB_NAME='your_database'
export DB_USER='your_username'
export DB_PASSWORD='your_password'
export USE_ENV_CONFIG='true'
```

---

## 📋 步驟 3：確認 SQL 查詢

您的 SQL 查詢已經設定在腳本中（約第 45-67 行）：

```sql
SELECT
        oli.name
FROM
    OP_buy_DB.order_list_item AS oli
...
```

如果需要修改：
- 編輯 `db_export_automation.py`
- 找到 `SQL_QUERY = """` 這一行
- 修改 SQL 內容

**⚠️ 注意：** 不需要在 SQL 中加入 `LIMIT` 或 `OFFSET`，腳本會自動分批處理。

---

## 📋 步驟 4：確認分批匯出設定

腳本已經預設啟用分批匯出（約第 74-75 行）：

```python
BATCH_EXPORT = True   # 已啟用分批匯出
BATCH_SIZE = 10000    # 每個檔案 10,000 筆資料
```

**批次大小建議：**
- 資料量 < 10 萬筆：`BATCH_SIZE = 10000`（預設）
- 資料量 10-50 萬筆：`BATCH_SIZE = 50000`
- 資料量 > 50 萬筆：`BATCH_SIZE = 100000`

如果還是遇到記憶體問題，可以降低 `BATCH_SIZE`（例如改為 5000）。

---

## 📋 步驟 5：執行腳本

### 方式 A：使用腳本中的設定

```bash
cd ~/WP_Bot
python3 db_export_automation.py
```

### 方式 B：使用環境變數

```bash
cd ~/WP_Bot
USE_ENV_CONFIG=true python3 db_export_automation.py
```

---

## 📁 匯出檔案位置

CSV 檔案會自動儲存在：

```
~/db_exports/export_YYYYMMDD_HHMMSS_part001.csv
~/db_exports/export_YYYYMMDD_HHMMSS_part002.csv
~/db_exports/export_YYYYMMDD_HHMMSS_part003.csv
...
```

完整路徑範例：
```
~/db_exports/export_20250116_143022_part001.csv
~/db_exports/export_20250116_143022_part002.csv
```

---

## ✅ 執行結果範例

執行成功時，您會看到類似以下的輸出：

```
==================================================
PostgreSQL 資料庫自動匯出工具
==================================================
🔌 正在連線 MYSQL 資料庫...
✅ 成功連線到 MYSQL 資料庫: OP_buy_DB
📦 啟用分批匯出模式（每 10000 筆為一個檔案）
💡 此模式可避免記憶體不足問題
✅ 已匯出: export_20250116_143022_part001.csv (10000 筆，2.5 MB)
✅ 已匯出: export_20250116_143022_part002.csv (10000 筆，2.5 MB)
✅ 已匯出: export_20250116_143022_part003.csv (5000 筆，1.2 MB)
✅ 分批匯出完成，共 3 個檔案
   總大小: 6.2 MB
📁 匯出檔案列表:
   1. ~/db_exports/export_20250116_143022_part001.csv
   2. ~/db_exports/export_20250116_143022_part002.csv
   3. ~/db_exports/export_20250116_143022_part003.csv
==================================================
✅ 執行成功完成
```

---

## 🐛 常見問題

### 問題 1：找不到 pymysql

```bash
pip3 install pymysql
```

### 問題 2：連線失敗

檢查：
- 資料庫主機、連接埠是否正確
- 使用者名稱、密碼是否正確
- 資料庫名稱是否正確
- 是否需要 VPN 連線（腳本會自動檢查）

### 問題 3：VPN 檢查失敗

如果不需要 VPN 檢查，編輯腳本：

```python
CHECK_VPN = False  # 設為 False 跳過 VPN 檢查
```

### 問題 4：還是記憶體不足

降低批次大小：

```python
BATCH_SIZE = 5000  # 改為 5000 或更小
```

---

## 💡 進階設定

### 修改匯出目錄

編輯腳本（約第 70 行）：

```python
EXPORT_DIR = Path('/path/to/your/exports')  # 自訂目錄
```

### 關閉分批匯出（使用單一檔案）

```python
BATCH_EXPORT = False  # 改為 False
```

**⚠️ 注意：** 單一檔案模式會載入所有資料到記憶體，可能導致記憶體不足。

---

## 📞 需要協助？

如果遇到問題，請提供：
1. 錯誤訊息
2. 資料庫類型（MySQL/PostgreSQL）
3. 資料量大小（大約幾筆）
