# 您的 SQL 分批查詢版本

## 📝 原始查詢

```sql
SELECT
        oli.name
FROM
    OP_buy_DB.order_list_item AS oli
JOIN
    OP_buy_DB.order_list AS ol ON oli.order_list_id = ol.id
JOIN
    OP_buy_DB.`member` AS m ON ol.member_id = m.id
WHERE
    oli.created_at >= '2025-01-01 00:00:00'
AND
    oli.created_at <= '2025-12-31 23:59:59'
AND
    (
        (m.email IS NOT NULL AND m.email != '')
        OR
        (m.phone IS NOT NULL AND m.phone REGEXP '^[0-9]+$')
    );
```

## 🔄 分批查詢版本（加入 ORDER BY 和 LIMIT/OFFSET）

### ⚠️ 重要：先查詢總筆數

執行以下查詢，確認總共有多少筆資料：

```sql
SELECT COUNT(*) as total_count
FROM
    OP_buy_DB.order_list_item AS oli
JOIN
    OP_buy_DB.order_list AS ol ON oli.order_list_id = ol.id
JOIN
    OP_buy_DB.`member` AS m ON ol.member_id = m.id
WHERE
    oli.created_at >= '2025-01-01 00:00:00'
AND
    oli.created_at <= '2025-12-31 23:59:59'
AND
    (
        (m.email IS NOT NULL AND m.email != '')
        OR
        (m.phone IS NOT NULL AND m.phone REGEXP '^[0-9]+$')
    );
```

記下總筆數，例如：如果總共 50,000 筆，每批 10,000 筆，就需要 5 個批次。

---

## 📦 批次 1：第 1-10,000 筆

```sql
SELECT
        oli.name
FROM
    OP_buy_DB.order_list_item AS oli
JOIN
    OP_buy_DB.order_list AS ol ON oli.order_list_id = ol.id
JOIN
    OP_buy_DB.`member` AS m ON ol.member_id = m.id
WHERE
    oli.created_at >= '2025-01-01 00:00:00'
AND
    oli.created_at <= '2025-12-31 23:59:59'
AND
    (
        (m.email IS NOT NULL AND m.email != '')
        OR
        (m.phone IS NOT NULL AND m.phone REGEXP '^[0-9]+$')
    )
ORDER BY oli.id ASC  -- 確保順序一致
LIMIT 10000 OFFSET 0;
```

**匯出為：** `export_part001.csv`

---

## 📦 批次 2：第 10,001-20,000 筆

```sql
SELECT
        oli.name
FROM
    OP_buy_DB.order_list_item AS oli
JOIN
    OP_buy_DB.order_list AS ol ON oli.order_list_id = ol.id
JOIN
    OP_buy_DB.`member` AS m ON ol.member_id = m.id
WHERE
    oli.created_at >= '2025-01-01 00:00:00'
AND
    oli.created_at <= '2025-12-31 23:59:59'
AND
    (
        (m.email IS NOT NULL AND m.email != '')
        OR
        (m.phone IS NOT NULL AND m.phone REGEXP '^[0-9]+$')
    )
ORDER BY oli.id ASC
LIMIT 10000 OFFSET 10000;
```

**匯出為：** `export_part002.csv`

---

## 📦 批次 3：第 20,001-30,000 筆

```sql
SELECT
        oli.name
FROM
    OP_buy_DB.order_list_item AS oli
JOIN
    OP_buy_DB.order_list AS ol ON oli.order_list_id = ol.id
JOIN
    OP_buy_DB.`member` AS m ON ol.member_id = m.id
WHERE
    oli.created_at >= '2025-01-01 00:00:00'
AND
    oli.created_at <= '2025-12-31 23:59:59'
AND
    (
        (m.email IS NOT NULL AND m.email != '')
        OR
        (m.phone IS NOT NULL AND m.phone REGEXP '^[0-9]+$')
    )
ORDER BY oli.id ASC
LIMIT 10000 OFFSET 20000;
```

**匯出為：** `export_part003.csv`

---

## 📋 操作步驟

1. **先執行 COUNT 查詢**，確認總筆數
2. **計算需要幾個批次**：總筆數 ÷ 10000（無條件進位）
3. **依序執行每個批次**：
   - 批次 1：OFFSET 0
   - 批次 2：OFFSET 10000
   - 批次 3：OFFSET 20000
   - ...依此類推
4. **每次匯出時命名**：`export_part001.csv`、`export_part002.csv`...

---

## 💡 批次大小調整

如果 10,000 筆還是太大，可以改為：

- **5,000 筆/批次**：`LIMIT 5000 OFFSET 0`、`OFFSET 5000`、`OFFSET 10000`...
- **20,000 筆/批次**：`LIMIT 20000 OFFSET 0`、`OFFSET 20000`、`OFFSET 40000`...

---

## ⚠️ 注意事項

1. **ORDER BY 很重要**：必須加入 `ORDER BY oli.id ASC` 確保每次查詢順序一致
2. **如果沒有 id 欄位**：可以用 `ORDER BY oli.created_at ASC, oli.id ASC`
3. **最後一個批次**：如果查詢結果少於 LIMIT 數量，表示已經完成

---

## 🔧 如果還是遇到記憶體問題

如果分批查詢後，單一批次還是太大，可以：
- 縮小批次大小（改為 5000 或更小）
- 或使用 Python 腳本自動處理（我可以幫您設定）
