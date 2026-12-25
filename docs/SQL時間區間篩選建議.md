# SQL 時間區間篩選建議

## 當前 SQL 分析

您的 SQL 目前**沒有時間區間篩選條件**，可以添加在以下位置：

## 建議修改方案

### 方案 1：根據「訂單付款截止時間」篩選（推薦）

由於您的 SELECT 中已經有 `payment_expired_at`，這是最直觀的篩選方式：

```sql
select
	o.payment_expired_at  AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei' as "訂單付款截止時間",
    o.slug as order_id,
    min(retailer_stores."name") as kol_name,
    sum(oi.suppliable_quantity*cs.campaign_price) as order_amount,
    min(supplier_stores."name") as supplier_name,
    min(campaigns.slug) as campaign_id,
    min(campaigns.title) as campaign_name
from orders o
-- order items
join order_items oi on oi.order_id = o.id
join campaign_sku cs on cs.id = oi.campaign_sku_id 
-- supplier
left join campaign_retailer cr on cr.id = o.campaign_retailer_id
left join campaigns on campaigns.id = cr.campaign_id 
join stores supplier_stores on supplier_stores.id = campaigns.supplier_id 
	and supplier_stores.is_test = false
-- retailer(kol)
left join retailers on retailers.id = cr.retailer_id
join stores retailer_stores on retailer_stores.id = retailers.store_id  
	and retailer_stores.is_test = false
-- two version orders 
where o.supplier_status in ('canceled')
    -- 添加時間區間篩選：訂單付款截止時間
    and o.payment_expired_at >= '2024-01-01 00:00:00'::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    and o.payment_expired_at <= '2024-12-31 23:59:59'::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
group by o.id;
```

### 方案 2：根據「訂單建立時間」篩選（最常用）

通常訂單管理系統會根據訂單建立時間來篩選：

```sql
select
	o.payment_expired_at  AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei' as "訂單付款截止時間",
    o.slug as order_id,
    min(retailer_stores."name") as kol_name,
    sum(oi.suppliable_quantity*cs.campaign_price) as order_amount,
    min(supplier_stores."name") as supplier_name,
    min(campaigns.slug) as campaign_id,
    min(campaigns.title) as campaign_name
from orders o
-- order items
join order_items oi on oi.order_id = o.id
join campaign_sku cs on cs.id = oi.campaign_sku_id 
-- supplier
left join campaign_retailer cr on cr.id = o.campaign_retailer_id
left join campaigns on campaigns.id = cr.campaign_id 
join stores supplier_stores on supplier_stores.id = campaigns.supplier_id 
	and supplier_stores.is_test = false
-- retailer(kol)
left join retailers on retailers.id = cr.retailer_id
join stores retailer_stores on retailer_stores.id = retailers.store_id  
	and retailer_stores.is_test = false
-- two version orders 
where o.supplier_status in ('canceled')
    -- 添加時間區間篩選：訂單建立時間（假設欄位名為 created_at）
    and o.created_at >= '2024-01-01 00:00:00'::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    and o.created_at <= '2024-12-31 23:59:59'::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
group by o.id;
```

### 方案 3：使用 BETWEEN 語法（更簡潔）

```sql
where o.supplier_status in ('canceled')
    -- 使用 BETWEEN 語法
    and o.created_at between 
        '2024-01-01 00:00:00'::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
        and 
        '2024-12-31 23:59:59'::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
```

### 方案 4：使用日期範圍（不包含時間）

如果只需要日期，不需要精確到秒：

```sql
where o.supplier_status in ('canceled')
    -- 只比較日期部分
    and date(o.created_at AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei') >= '2024-01-01'
    and date(o.created_at AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei') <= '2024-12-31'
```

## 常見時間欄位建議

根據您的業務需求，可以選擇以下時間欄位：

| 欄位名稱 | 用途 | 適用場景 |
|---------|------|---------|
| `created_at` | 訂單建立時間 | 最常用，查詢「訂單成立日期」 |
| `payment_expired_at` | 付款截止時間 | 查詢即將到期的訂單 |
| `paid_at` | 付款時間 | 查詢已付款訂單的時間範圍 |
| `shipped_at` | 出貨時間 | 查詢「訂單出貨日期」 |
| `updated_at` | 最後更新時間 | 查詢最近修改的訂單 |

## 完整範例：支援多種時間篩選

```sql
select
	o.payment_expired_at  AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei' as "訂單付款截止時間",
    o.created_at AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Taipei' as "訂單建立時間",
    o.slug as order_id,
    min(retailer_stores."name") as kol_name,
    sum(oi.suppliable_quantity*cs.campaign_price) as order_amount,
    min(supplier_stores."name") as supplier_name,
    min(campaigns.slug) as campaign_id,
    min(campaigns.title) as campaign_name
from orders o
-- order items
join order_items oi on oi.order_id = o.id
join campaign_sku cs on cs.id = oi.campaign_sku_id 
-- supplier
left join campaign_retailer cr on cr.id = o.campaign_retailer_id
left join campaigns on campaigns.id = cr.campaign_id 
join stores supplier_stores on supplier_stores.id = campaigns.supplier_id 
	and supplier_stores.is_test = false
-- retailer(kol)
left join retailers on retailers.id = cr.retailer_id
join stores retailer_stores on retailer_stores.id = retailers.store_id  
	and retailer_stores.is_test = false
-- two version orders 
where o.supplier_status in ('canceled')
    -- 訂單建立時間篩選（對應前端的「訂單成立日期」）
    and o.created_at >= :start_date::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    and o.created_at <= :end_date::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    -- 可選：訂單出貨時間篩選（對應前端的「訂單出貨日期」）
    -- and o.shipped_at >= :ship_start_date::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    -- and o.shipped_at <= :ship_end_date::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
group by o.id;
```

## 參數化查詢建議

如果使用參數化查詢（推薦，防止 SQL Injection）：

```sql
where o.supplier_status in ('canceled')
    and o.created_at >= $1::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    and o.created_at <= $2::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
```

或使用命名參數：

```sql
where o.supplier_status in ('canceled')
    and o.created_at >= :start_date::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
    and o.created_at <= :end_date::timestamp AT TIME ZONE 'Asia/Taipei' AT TIME ZONE 'UTC'
```

## 時間區間驗證建議

建議在應用層添加驗證，確保：
- 結束日期不能早於開始日期
- 日期範圍不能超過 180 天（如您的前端驗證）
- 日期不能是未來日期（根據業務需求）

## 注意事項

1. **時區處理**：您的資料庫可能儲存 UTC 時間，查詢時需要轉換為台灣時區
2. **索引優化**：如果經常根據時間篩選，建議在 `created_at` 等欄位建立索引
3. **效能考量**：日期範圍過大可能影響查詢效能，建議限制範圍或使用分頁
