# Forminator 防機器人解決方案完整指南

## 🎯 問題描述

Forminator 表單被機器人大量灌入測試留言，需要有效的防護機制。

## 🛡️ 解決方案（依推薦順序）

### 方案 1：啟用 Forminator 內建的 reCAPTCHA（最推薦）

#### 步驟 1：取得 reCAPTCHA 金鑰

1. 前往 Google reCAPTCHA 網站：https://www.google.com/recaptcha/admin/create
2. 登入 Google 帳號
3. 建立新的網站：
   - **標籤**：輸入網站名稱（如：我的網站表單）
   - **reCAPTCHA 類型**：選擇 **reCAPTCHA v3**（推薦，用戶無感）或 **reCAPTCHA v2**（需要勾選）
   - **網域**：輸入您的網站網域（如：example.com）
4. 接受服務條款並提交
5. 複製 **網站金鑰（Site Key）** 和 **密鑰（Secret Key）**

#### 步驟 2：在 Forminator 中設定

1. 進入 WordPress 後台
2. 前往 **Forminator → Settings → reCAPTCHA**
3. 選擇 reCAPTCHA 版本：
   - **reCAPTCHA v3**（推薦，無感驗證）
   - **reCAPTCHA v2**（需要用戶勾選）
4. 填入：
   - **Site Key**：貼上網站金鑰
   - **Secret Key**：貼上密鑰
5. 儲存設定

#### 步驟 3：在表單中啟用

1. 編輯您的 Forminator 表單
2. 在表單編輯器中，點擊左側的 **「驗證」** 或 **「Security」**
3. 找到 **reCAPTCHA** 選項
4. 啟用 reCAPTCHA
5. 儲存表單

#### reCAPTCHA v3 vs v2 比較

| 特性 | reCAPTCHA v3 | reCAPTCHA v2 |
|------|-------------|-------------|
| 用戶體驗 | ✅ 完全無感，自動驗證 | ⚠️ 需要勾選「我不是機器人」 |
| 防護效果 | ✅ 優秀 | ✅ 優秀 |
| 設定難度 | ✅ 簡單 | ✅ 簡單 |
| 推薦度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

---

### 方案 2：使用 hCaptcha（免費替代方案）

如果不想使用 Google 服務，可以使用 hCaptcha：

#### 步驟 1：註冊 hCaptcha

1. 前往：https://www.hcaptcha.com/
2. 註冊帳號
3. 建立新網站
4. 取得 **Site Key** 和 **Secret Key**

#### 步驟 2：在 Forminator 中設定

1. 前往 **Forminator → Settings → hCaptcha**
2. 填入 Site Key 和 Secret Key
3. 在表單中啟用 hCaptcha

---

### 方案 3：啟用 Forminator 的 Honeypot（蜜罐）

Honeypot 是一個隱藏欄位，只有機器人會填寫：

#### 設定步驟

1. 編輯 Forminator 表單
2. 前往 **Settings → Behavior**
3. 啟用 **「Enable Honeypot Protection」**
4. 儲存表單

**優點：** 完全免費，用戶無感  
**缺點：** 防護效果較弱，只能阻擋簡單機器人

---

### 方案 4：使用 Cloudflare Turnstile（新興方案）

Cloudflare 提供的免費防機器人服務：

#### 步驟 1：取得 Turnstile 金鑰

1. 登入 Cloudflare 控制台
2. 前往 **Turnstile** 設定
3. 建立新的網站
4. 取得 **Site Key** 和 **Secret Key**

#### 步驟 2：在 Forminator 中設定

如果 Forminator 支援 Turnstile，在設定中填入金鑰。如果不支援，可能需要使用外掛或自訂程式碼。

---

### 方案 5：使用 WordPress 防機器人外掛

#### 推薦外掛

1. **Wordfence Security**
   - 功能：防火牆、速率限制、IP 封鎖
   - 安裝：WordPress 外掛庫搜尋「Wordfence」

2. **WP Armour**
   - 功能：Honeypot、時間驗證
   - 安裝：WordPress 外掛庫搜尋「WP Armour」

3. **Cleantalk Spam Protection**
   - 功能：AI 防垃圾訊息
   - 安裝：WordPress 外掛庫搜尋「Cleantalk」

---

### 方案 6：伺服器層級防護

#### 6.1 使用 .htaccess 限制提交頻率

在 WordPress 根目錄的 `.htaccess` 中加入：

```apache
# 限制表單提交頻率（每分鐘最多 3 次）
<IfModule mod_evasive20.c>
    DOSHashTableSize    2048
    DOSPageCount        3
    DOSPageInterval     1
    DOSSiteCount        50
    DOSSiteInterval     1
    DOSBlockingPeriod   600
</IfModule>
```

#### 6.2 封鎖特定 IP 或 IP 範圍

在 `.htaccess` 中：

```apache
# 封鎖特定 IP
<Limit GET POST>
    order allow,deny
    deny from 123.456.789.0
    allow from all
</Limit>
```

#### 6.3 使用 Cloudflare 防火牆規則

如果使用 Cloudflare：

1. 登入 Cloudflare 控制台
2. 前往 **Security → WAF → Custom Rules**
3. 建立規則：
   - **規則名稱**：Block Form Spam
   - **條件**：`(http.request.uri.path contains "/wp-admin/admin-ajax.php") and (http.request.method eq "POST")`
   - **動作**：Challenge 或 Block

---

### 方案 7：自訂驗證機制

#### 7.1 時間驗證（防止快速提交）

在表單中加入隱藏的「提交時間」欄位，檢查提交間隔：

```php
// 在 functions.php 中加入
add_action('forminator_custom_form_submit_before', 'check_form_submit_time', 10, 3);
function check_form_submit_time($entry, $form_id, $form_data) {
    $last_submit = get_transient('form_submit_' . $_SERVER['REMOTE_ADDR']);
    
    if ($last_submit && (time() - $last_submit) < 30) {
        wp_die('提交過於頻繁，請稍後再試。');
    }
    
    set_transient('form_submit_' . $_SERVER['REMOTE_ADDR'], time(), 60);
}
```

#### 7.2 自訂問題驗證

在表單中加入簡單的數學問題或文字驗證：

1. 在 Forminator 表單中加入 **「計算」** 欄位
2. 設定問題：如「2 + 3 = ?」
3. 設定正確答案：5
4. 只有答對才能提交

---

### 方案 8：IP 封鎖和速率限制

#### 使用外掛：Limit Login Attempts Reloaded

1. 安裝外掛「Limit Login Attempts Reloaded」
2. 設定：
   - **允許嘗試次數**：3
   - **鎖定時間**：60 分鐘
   - **封鎖時間**：24 小時

#### 手動封鎖 IP

在 WordPress 後台查看表單提交記錄，找出重複提交的 IP，手動封鎖。

---

## 🎯 推薦組合方案

### 最佳防護組合（推薦）

1. ✅ **reCAPTCHA v3**（主要防護）
2. ✅ **Honeypot**（輔助防護）
3. ✅ **Wordfence Security**（伺服器層級防護）
4. ✅ **Cloudflare**（CDN 層級防護，如果使用）

### 經濟實惠組合

1. ✅ **hCaptcha**（免費替代 reCAPTCHA）
2. ✅ **Honeypot**（免費）
3. ✅ **WP Armour**（免費外掛）

---

## 📊 各方案比較表

| 方案 | 防護效果 | 用戶體驗 | 成本 | 設定難度 | 推薦度 |
|------|---------|---------|------|---------|--------|
| reCAPTCHA v3 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 免費 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| reCAPTCHA v2 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 免費 | ⭐⭐ | ⭐⭐⭐⭐ |
| hCaptcha | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 免費 | ⭐⭐ | ⭐⭐⭐⭐ |
| Honeypot | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 免費 | ⭐ | ⭐⭐⭐ |
| Cloudflare Turnstile | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 免費 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| Wordfence | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 免費/付費 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 自訂驗證 | ⭐⭐ | ⭐⭐⭐ | 免費 | ⭐⭐⭐⭐ | ⭐⭐ |

---

## 🚀 快速實施步驟（5 分鐘設定）

### 步驟 1：啟用 reCAPTCHA v3（3 分鐘）

1. 前往 https://www.google.com/recaptcha/admin/create
2. 建立網站，選擇 reCAPTCHA v3
3. 複製 Site Key 和 Secret Key
4. 在 Forminator → Settings → reCAPTCHA 中填入
5. 在表單中啟用 reCAPTCHA

### 步驟 2：啟用 Honeypot（1 分鐘）

1. 編輯表單
2. Settings → Behavior → 啟用 Honeypot

### 步驟 3：安裝 Wordfence（1 分鐘）

1. WordPress 後台 → 外掛 → 新增
2. 搜尋「Wordfence Security」
3. 安裝並啟用
4. 基本設定完成

---

## 🔍 監控和檢查

### 檢查表單提交記錄

1. 前往 **Forminator → Submissions**
2. 查看提交記錄
3. 檢查是否有異常模式：
   - 相同 IP 大量提交
   - 提交時間間隔很短
   - 內容相似或重複

### 使用 Google Analytics 監控

設定事件追蹤，監控表單提交行為。

---

## 🐛 疑難排解

### 問題 1：reCAPTCHA 不顯示

**解決方案：**
- 檢查 Site Key 和 Secret Key 是否正確
- 確認網域設定正確
- 清除快取

### 問題 2：正常用戶被阻擋

**解決方案：**
- 降低 reCAPTCHA 分數閾值
- 檢查 IP 是否被誤封
- 調整速率限制設定

### 問題 3：仍然有機器人通過

**解決方案：**
- 啟用多層防護（reCAPTCHA + Honeypot + Wordfence）
- 檢查是否有繞過機制
- 考慮使用付費防護服務

---

## 📝 額外建議

1. **定期檢查提交記錄**：每週檢查一次，找出異常模式
2. **更新外掛**：保持 Forminator 和防護外掛最新版本
3. **備份資料**：定期備份表單提交資料
4. **監控伺服器日誌**：檢查伺服器錯誤日誌
5. **使用 CDN**：如果可能，使用 Cloudflare 等 CDN 服務

---

## 🎉 完成！

設定完成後，您的表單應該可以有效阻擋大部分機器人攻擊。建議從 **reCAPTCHA v3 + Honeypot** 開始，這是最簡單且有效的組合。
