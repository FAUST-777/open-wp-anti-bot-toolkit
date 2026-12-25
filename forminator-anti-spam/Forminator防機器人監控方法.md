# Forminator 防機器人監控方法

## 📊 方法 1：查看表單提交記錄（最簡單）

### 步驟：
1. 進入 WordPress 後台
2. 前往 **Forminator → Submissions**（表單提交）
3. 查看提交記錄

### 判斷標準：

#### ✅ 防護成功（正常情況）
- 提交數量明顯減少
- 提交時間分散（不會短時間內大量提交）
- 提交內容多樣化（不是重複的測試內容）
- IP 地址多樣化

#### ⚠️ 可能仍有機器人（需要加強防護）
- 短時間內大量提交（例如：1 分鐘內 10+ 筆）
- 提交內容相似或重複
- 相同 IP 地址多次提交
- 提交時間異常（例如：凌晨 2-5 點大量提交）

---

## 📊 方法 2：檢查被阻擋的提交（需要程式碼）

### 加入日誌記錄功能

在 WordPress 的 `functions.php` 中加入以下程式碼：

```php
// 記錄被 Honeypot 阻擋的提交
add_action('forminator_custom_form_submit_before', 'log_blocked_submissions', 10, 3);
function log_blocked_submissions($entry, $form_id, $form_data) {
    $user_ip = $_SERVER['REMOTE_ADDR'];
    $user_agent = $_SERVER['HTTP_USER_AGENT'] ?? 'Unknown';
    $timestamp = current_time('mysql');
    
    // 檢查是否為可疑提交
    $is_suspicious = false;
    $reasons = array();
    
    // 檢查 1：Honeypot 欄位被填寫（如果 Forminator 有提供這個資訊）
    // 注意：Forminator 的 Honeypot 是自動處理的，可能不會觸發這個 hook
    
    // 檢查 2：提交時間過快
    $last_submit = get_transient('form_submit_time_' . $user_ip);
    if ($last_submit && (time() - $last_submit) < 5) {
        $is_suspicious = true;
        $reasons[] = '提交過快（少於 5 秒）';
    }
    set_transient('form_submit_time_' . $user_ip, time(), 60);
    
    // 檢查 3：相同 IP 短時間內多次提交
    $submit_count_key = 'form_submit_count_' . $user_ip;
    $submit_count = get_transient($submit_count_key);
    if ($submit_count && $submit_count >= 3) {
        $is_suspicious = true;
        $reasons[] = '短時間內多次提交（' . $submit_count . ' 次）';
    }
    $count = $submit_count ? $submit_count + 1 : 1;
    set_transient($submit_count_key, $count, 300); // 5 分鐘內
    
    // 如果可疑，記錄到日誌
    if ($is_suspicious) {
        $log_message = sprintf(
            '[Forminator Blocked] IP: %s | Time: %s | Reasons: %s | User-Agent: %s | Form ID: %d',
            $user_ip,
            $timestamp,
            implode(', ', $reasons),
            $user_agent,
            $form_id
        );
        
        // 寫入 WordPress 除錯日誌
        error_log($log_message);
        
        // 或寫入自訂日誌檔案
        $log_file = WP_CONTENT_DIR . '/forminator-blocked.log';
        file_put_contents($log_file, $log_message . "\n", FILE_APPEND);
    }
}
```

### 查看日誌：
1. **WordPress 除錯日誌**：
   - 在 `wp-config.php` 中啟用：
     ```php
     define('WP_DEBUG', true);
     define('WP_DEBUG_LOG', true);
     ```
   - 日誌位置：`/wp-content/debug.log`

2. **自訂日誌檔案**：
   - 位置：`/wp-content/forminator-blocked.log`
   - 可用 FTP 或檔案管理器查看

---

## 📊 方法 3：分析提交模式（手動檢查）

### 檢查項目：

#### 1. 提交頻率
```sql
-- 在資料庫中查詢（如果表單資料存在資料庫）
SELECT 
    DATE_FORMAT(created_at, '%Y-%m-%d %H:00:00') as hour,
    COUNT(*) as count,
    COUNT(DISTINCT ip_address) as unique_ips
FROM forminator_submissions
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
GROUP BY hour
ORDER BY hour;
```

#### 2. IP 地址分析
- 查看是否有單一 IP 大量提交
- 檢查是否有已知的機器人 IP（可使用 IP 黑名單服務）

#### 3. 提交時間模式
- 正常用戶：提交時間分散，集中在白天
- 機器人：可能 24 小時不間斷，或集中在特定時段

---

## 📊 方法 4：使用 Google Analytics 監控

### 設定事件追蹤：

1. 在表單提交成功後觸發事件：
```javascript
// 在表單提交成功後（Forminator 的 JavaScript hook）
jQuery(document).on('forminator:form:submit:success', function(e, form_id, response) {
    // 追蹤表單提交
    if (typeof gtag !== 'undefined') {
        gtag('event', 'form_submit', {
            'event_category': 'Forminator',
            'event_label': 'Form ID: ' + form_id,
            'value': 1
        });
    }
});
```

2. 在 Google Analytics 中查看：
   - 前往 **行為 → 事件**
   - 查看表單提交事件
   - 分析提交時間和頻率

---

## 📊 方法 5：設定監控告警（進階）

### 使用外掛：WP Security Audit Log

1. 安裝外掛「WP Security Audit Log」
2. 設定告警規則：
   - 短時間內大量表單提交
   - 相同 IP 多次提交
   - 異常提交時間

### 自訂告警程式碼：

```php
// 在 functions.php 中加入
add_action('forminator_custom_form_submit', 'check_submission_rate', 10, 3);
function check_submission_rate($entry, $form_id, $form_data) {
    $user_ip = $_SERVER['REMOTE_ADDR'];
    $rate_key = 'form_submit_rate_' . $user_ip;
    
    // 取得過去 1 分鐘的提交次數
    $submissions = get_transient($rate_key);
    $count = $submissions ? $submissions + 1 : 1;
    
    // 如果 1 分鐘內超過 5 次，發送告警
    if ($count >= 5) {
        // 發送 Email 告警
        $admin_email = get_option('admin_email');
        $subject = '⚠️ 表單異常提交警告';
        $message = sprintf(
            "檢測到異常表單提交：\n\nIP: %s\n1 分鐘內提交次數: %d\n時間: %s",
            $user_ip,
            $count,
            current_time('mysql')
        );
        wp_mail($admin_email, $subject, $message);
        
        // 記錄到日誌
        error_log('[Forminator Alert] ' . $message);
    }
    
    set_transient($rate_key, $count, 60); // 1 分鐘過期
}
```

---

## 📊 方法 6：對比測試（最直接）

### 測試步驟：

1. **記錄啟用防護前的數據**（如果還有記錄）：
   - 每日提交數量
   - 提交時間分布
   - 可疑提交特徵

2. **啟用防護後觀察**：
   - 每日提交數量是否減少
   - 提交品質是否提升（內容多樣化）
   - 是否還有明顯的機器人特徵

3. **對比分析**：
   - 如果提交數量明顯減少，且剩餘提交看起來正常 → 防護成功
   - 如果仍有大量可疑提交 → 需要加強防護

---

## 🎯 快速檢查清單

每天檢查以下項目：

- [ ] **提交數量**：是否在合理範圍內？
- [ ] **提交時間**：是否分散，還是集中在短時間？
- [ ] **IP 地址**：是否有單一 IP 大量提交？
- [ ] **提交內容**：是否多樣化，還是重複相似？
- [ ] **錯誤日誌**：是否有被阻擋的記錄？

---

## 💡 判斷標準總結

### ✅ 防護成功的跡象：
1. 提交數量明顯減少（減少 50% 以上）
2. 剩餘提交看起來正常（內容多樣、時間分散）
3. 沒有短時間內大量提交的情況
4. IP 地址多樣化

### ⚠️ 需要加強防護的跡象：
1. 仍有大量可疑提交
2. 短時間內大量提交（例如：1 分鐘 10+ 筆）
3. 相同 IP 重複提交
4. 提交內容重複或相似

---

## 🔧 如果發現仍有機器人

1. **加強 Honeypot**：確保已啟用
2. **啟用 reCAPTCHA v3**：提供更強防護
3. **加入時間限制**：防止快速提交
4. **封鎖可疑 IP**：手動或自動封鎖
5. **使用進階外掛**：如 Wordfence Security
