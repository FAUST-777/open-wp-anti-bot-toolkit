# DBeaver 分批匯出 SQL 範例

## 🎯 方法說明

在您的 SQL 查詢中加入 `LIMIT` 和 `OFFSET`，分批查詢並分別匯出。

## 📝 範例 SQL

假設您的原始 SQL 是：

```sql
SELECT 
    o.payment_expired_at AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei' as "訂單付款截止時間",
    o.slug as order_id,
    min(retailer_stores."name") as kol_name,
    sum(oi.suppliable_quantity*cs.campaign_price) as order_amount,
    min(supplier_stores."name") as supplier_name,
    min(campaigns.slug) as campaign_id,
    min(campaigns.title) as campaign_name
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN campaign_sku cs ON cs.id = oi.campaign_sku_id 
LEFT JOIN campaign_retailer cr ON cr.id = o.campaign_retailer_id
LEFT JOIN campaigns ON campaigns.id = cr.campaign_id 
JOIN stores supplier_stores ON supplier_stores.id = campaigns.supplier_id 
    AND supplier_stores.is_test = false
LEFT JOIN retailers ON retailers.id = cr.retailer_id
JOIN stores retailer_stores ON retailer_stores.id = retailers.store_id  
    AND retailer_stores.is_test = false
WHERE o.supplier_status IN ('canceled')
GROUP BY o.id;
```

## 🔄 分批查詢版本

### 批次 1（第 1-10000 筆）
```sql
SELECT 
    o.payment_expired_at AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei' as "訂單付款截止時間",
    o.slug as order_id,
    min(retailer_stores."name") as kol_name,
    sum(oi.suppliable_quantity*cs.campaign_price) as order_amount,
    min(supplier_stores."name") as supplier_name,
    min(campaigns.slug) as campaign_id,
    min(campaigns.title) as campaign_name
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN campaign_sku cs ON cs.id = oi.campaign_sku_id 
LEFT JOIN campaign_retailer cr ON cr.id = o.campaign_retailer_id
LEFT JOIN campaigns ON campaigns.id = cr.campaign_id 
JOIN stores supplier_stores ON supplier_stores.id = campaigns.supplier_id 
    AND supplier_stores.is_test = false
LEFT JOIN retailers ON retailers.id = cr.retailer_id
JOIN stores retailer_stores ON retailer_stores.id = retailers.store_id  
    AND retailer_stores.is_test = false
WHERE o.supplier_status IN ('canceled')
GROUP BY o.id
LIMIT 10000 OFFSET 0;
```

### 批次 2（第 10001-20000 筆）
```sql
-- 同上，但改為：
LIMIT 10000 OFFSET 10000;
```

### 批次 3（第 20001-30000 筆）
```sql
-- 同上，但改為：
LIMIT 10000 OFFSET 20000;
```

## 📋 操作步驟

1. **執行第一個批次**（OFFSET 0）
   - 執行 SQL
   - 匯出為 CSV，命名為 `export_part001.csv`

2. **執行第二個批次**（OFFSET 10000）
   - 修改 OFFSET 值
   - 執行 SQL
   - 匯出為 CSV，命名為 `export_part002.csv`

3. **重複直到沒有資料**
   - 如果查詢結果少於 10000 筆，表示已經完成

## 💡 進階技巧

### 自動計算需要幾個批次

先查詢總筆數：

```sql
SELECT COUNT(*) as total_count
FROM (
    SELECT o.id
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.id
    JOIN campaign_sku cs ON cs.id = oi.campaign_sku_id 
    LEFT JOIN campaign_retailer cr ON cr.id = o.campaign_retailer_id
    LEFT JOIN campaigns ON campaigns.id = cr.campaign_id 
    JOIN stores supplier_stores ON supplier_stores.id = campaigns.supplier_id 
        AND supplier_stores.is_test = false
    LEFT JOIN retailers ON retailers.id = cr.retailer_id
    JOIN stores retailer_stores ON retailer_stores.id = retailers.store_id  
        AND retailer_stores.is_test = false
    WHERE o.supplier_status IN ('canceled')
    GROUP BY o.id
) as subquery;
```

然後用總筆數除以 10000，就知道需要幾個批次。

## ⚠️ 注意事項

- 如果您的查詢有 `GROUP BY`，需要確保排序一致，否則可能會有重複或遺漏
- 建議在查詢最後加上 `ORDER BY` 確保順序一致
- 批次大小可以根據您的資料調整（5000、10000、20000 等）
