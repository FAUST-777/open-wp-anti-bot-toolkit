<?php
/**
 * Forminator 防機器人自訂程式碼
 * 將此程式碼加入 WordPress 的 functions.php 或建立為外掛
 */

// ============================================
// 1. 時間驗證（防止快速重複提交）
// ============================================

add_action('forminator_custom_form_submit_before', 'forminator_check_submit_rate', 10, 3);
function forminator_check_submit_rate($entry, $form_id, $form_data) {
    // 取得用戶 IP
    $user_ip = forminator_get_user_ip();
    
    // 檢查最後提交時間
    $last_submit = get_transient('forminator_submit_' . $user_ip);
    
    // 如果 30 秒內有提交記錄，阻擋
    if ($last_submit && (time() - $last_submit) < 30) {
        wp_die('提交過於頻繁，請稍後再試。', '提交失敗', array('response' => 429));
    }
    
    // 記錄本次提交時間
    set_transient('forminator_submit_' . $user_ip, time(), 60);
}

// ============================================
// 2. IP 黑名單檢查
// ============================================

add_action('forminator_custom_form_submit_before', 'forminator_check_blacklist', 10, 3);
function forminator_check_blacklist($entry, $form_id, $form_data) {
    $user_ip = forminator_get_user_ip();
    
    // IP 黑名單（請填入需要封鎖的 IP）
    $blacklist = array(
        // '123.456.789.0',
        // '192.168.1.100',
    );
    
    if (in_array($user_ip, $blacklist)) {
        wp_die('您的 IP 已被封鎖，無法提交表單。', '提交失敗', array('response' => 403));
    }
}

// ============================================
// 3. 檢查提交頻率（每小時限制）
// ============================================

add_action('forminator_custom_form_submit_before', 'forminator_check_hourly_limit', 10, 3);
function forminator_check_hourly_limit($entry, $form_id, $form_data) {
    $user_ip = forminator_get_user_ip();
    $transient_key = 'forminator_hourly_' . $user_ip;
    
    // 取得本小時的提交次數
    $submissions = get_transient($transient_key);
    
    // 如果超過 5 次，阻擋
    if ($submissions && $submissions >= 5) {
        wp_die('您本小時的提交次數已達上限，請稍後再試。', '提交失敗', array('response' => 429));
    }
    
    // 增加提交次數
    $count = $submissions ? $submissions + 1 : 1;
    set_transient($transient_key, $count, 3600); // 1 小時過期
}

// ============================================
// 4. 檢查表單欄位完整性（防止自動填充）
// ============================================

add_action('forminator_custom_form_submit_before', 'forminator_check_field_completeness', 10, 3);
function forminator_check_field_completeness($entry, $form_id, $form_data) {
    // 檢查必填欄位是否都有值
    $required_fields = array('name-1', 'phone-1', 'email-1'); // 根據您的表單欄位調整
    
    foreach ($required_fields as $field) {
        if (empty($form_data[$field])) {
            wp_die('請填寫所有必填欄位。', '提交失敗', array('response' => 400));
        }
    }
}

// ============================================
// 5. 檢查提交時間（防止夜間機器人）
// ============================================

add_action('forminator_custom_form_submit_before', 'forminator_check_submit_time', 10, 3);
function forminator_check_submit_time($entry, $form_id, $form_data) {
    $current_hour = (int)date('H');
    
    // 如果設定為只允許特定時間提交（例如：9:00 - 18:00）
    // 取消註解以下程式碼
    /*
    if ($current_hour < 9 || $current_hour >= 18) {
        wp_die('表單提交時間為 09:00 - 18:00，請在營業時間內提交。', '提交失敗', array('response' => 403));
    }
    */
}

// ============================================
// 6. 記錄可疑提交（用於分析）
// ============================================

add_action('forminator_custom_form_submit_after', 'forminator_log_suspicious_submission', 10, 3);
function forminator_log_suspicious_submission($entry, $form_id, $form_data) {
    $user_ip = forminator_get_user_ip();
    $user_agent = $_SERVER['HTTP_USER_AGENT'] ?? 'Unknown';
    
    // 檢查是否為可疑提交
    $is_suspicious = false;
    $reasons = array();
    
    // 檢查 1：沒有 User-Agent
    if (empty($user_agent) || $user_agent === 'Unknown') {
        $is_suspicious = true;
        $reasons[] = 'No User-Agent';
    }
    
    // 檢查 2：User-Agent 包含常見機器人標識
    $bot_patterns = array('bot', 'crawler', 'spider', 'scraper');
    foreach ($bot_patterns as $pattern) {
        if (stripos($user_agent, $pattern) !== false) {
            $is_suspicious = true;
            $reasons[] = 'Bot User-Agent';
            break;
        }
    }
    
    // 檢查 3：提交時間過快（少於 3 秒）
    $submit_time = get_transient('forminator_submit_time_' . $user_ip);
    if ($submit_time && (time() - $submit_time) < 3) {
        $is_suspicious = true;
        $reasons[] = 'Too Fast';
    }
    set_transient('forminator_submit_time_' . $user_ip, time(), 60);
    
    // 如果可疑，記錄到日誌
    if ($is_suspicious) {
        error_log(sprintf(
            '[Forminator Suspicious] IP: %s, User-Agent: %s, Reasons: %s, Form ID: %d',
            $user_ip,
            $user_agent,
            implode(', ', $reasons),
            $form_id
        ));
    }
}

// ============================================
// 7. 取得用戶真實 IP（處理代理）
// ============================================

function forminator_get_user_ip() {
    $ip_keys = array(
        'HTTP_CLIENT_IP',
        'HTTP_X_FORWARDED_FOR',
        'HTTP_X_FORWARDED',
        'HTTP_X_CLUSTER_CLIENT_IP',
        'HTTP_FORWARDED_FOR',
        'HTTP_FORWARDED',
        'REMOTE_ADDR'
    );
    
    foreach ($ip_keys as $key) {
        if (array_key_exists($key, $_SERVER) === true) {
            foreach (explode(',', $_SERVER[$key]) as $ip) {
                $ip = trim($ip);
                if (filter_var($ip, FILTER_VALIDATE_IP, FILTER_FLAG_NO_PRIV_RANGE | FILTER_FLAG_NO_RES_RANGE) !== false) {
                    return $ip;
                }
            }
        }
    }
    
    return $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0';
}

// ============================================
// 8. 在表單中加入隱藏驗證欄位（Honeypot）
// ============================================

add_action('forminator_custom_form_fields', 'forminator_add_honeypot_field');
function forminator_add_honeypot_field($form_id) {
    // 這個功能通常由 Forminator 內建提供
    // 如果沒有，可以在表單中加入一個隱藏的「網站」欄位
    // 只有機器人會填寫這個欄位
}

// ============================================
// 9. 檢查 Referer（防止直接 POST）
// ============================================

add_action('forminator_custom_form_submit_before', 'forminator_check_referer', 10, 3);
function forminator_check_referer($entry, $form_id, $form_data) {
    $referer = $_SERVER['HTTP_REFERER'] ?? '';
    $site_url = home_url();
    
    // 如果 Referer 不是來自自己的網站，可能是直接 POST
    if (!empty($referer) && strpos($referer, $site_url) === false) {
        // 記錄但不阻擋（有些正常情況可能沒有 Referer）
        error_log('[Forminator] Suspicious Referer: ' . $referer);
    }
}

// ============================================
// 10. 自訂驗證碼（簡單數學問題）
// ============================================

// 在表單中加入計算欄位，然後使用這個驗證
add_action('forminator_custom_form_submit_before', 'forminator_verify_calculation', 10, 3);
function forminator_verify_calculation($entry, $form_id, $form_data) {
    // 假設表單中有 calculation-1 欄位
    if (isset($form_data['calculation-1'])) {
        $user_answer = intval($form_data['calculation-1']);
        $correct_answer = 5; // 假設問題是 2 + 3 = ?
        
        if ($user_answer !== $correct_answer) {
            wp_die('驗證碼錯誤，請重新計算。', '提交失敗', array('response' => 400));
        }
    }
}

// ============================================
// 使用說明
// ============================================

/*
 * 將此檔案內容加入 WordPress 的 functions.php
 * 或建立為獨立外掛
 * 
 * 注意事項：
 * 1. 請根據您的表單欄位名稱調整程式碼
 * 2. 測試時先啟用部分功能，確認不影響正常用戶
 * 3. 定期檢查日誌，調整參數
 * 4. 建議與 reCAPTCHA 等服務配合使用
 */
