# Google Apps Script 監控與警示方案

## 📊 方法 1：內建執行記錄（最簡單）

### 查看執行記錄

1. 開啟 Google Apps Script 編輯器
2. 點擊左側 **「執行作業」**（時鐘圖示）
3. 可看到：
   - ✅ 執行時間
   - ✅ 執行狀態（成功/失敗）
   - ✅ 執行時長
   - ✅ 觸發類型（定時/手動）

### 查看錯誤詳情

- 點擊失敗的執行記錄
- 可看到錯誤訊息和堆疊追蹤

### 限制：
- ⚠️ 需要手動查看
- ⚠️ 不會主動通知
- ⚠️ 記錄保留約 30 天

---

## 📧 方法 2：失敗時發送 Email 警示（推薦）⭐⭐⭐⭐⭐

### 在腳本中加入錯誤處理和 Email 通知

```javascript
/**
 * 主函數 - 包裝在 try-catch 中，失敗時發送 Email
 */
function mainWithAlert() {
  try {
    // 您的實際邏輯
    yourActualFunction();
    
    // 成功時可選擇性記錄（可選）
    // logSuccess('執行成功');
    
  } catch (error) {
    // 失敗時發送 Email 警示
    sendErrorAlert(error);
    throw error; // 重新拋出，讓執行記錄顯示失敗
  }
}

/**
 * 發送錯誤警示 Email
 */
function sendErrorAlert(error) {
  const recipient = 'your-email@company.com'; // 改成您的 Email
  
  const subject = '⚠️ [Apps Script 警示] 腳本執行失敗';
  const body = `
【執行失敗通知】

時間：${new Date().toLocaleString('zh-TW')}
腳本：${ScriptApp.getScriptId()}

錯誤訊息：
${error.message}

錯誤堆疊：
${error.stack}

請檢查 Apps Script 執行記錄以取得更多詳情。
  `.trim();

  try {
    GmailApp.sendEmail(recipient, subject, body);
  } catch (emailError) {
    // 如果連 Email 都發不出去，至少記錄到日誌
    console.error('無法發送警示 Email:', emailError);
  }
}
```

### 設定定時觸發器

- 將觸發的函數改為 `mainWithAlert`（不是 `yourActualFunction`）

---

## 📧 方法 3：成功/失敗都發送通知（完整監控）

```javascript
/**
 * 主函數 - 成功和失敗都發送通知
 */
function mainWithFullMonitoring() {
  const startTime = new Date();
  const recipient = 'your-email@company.com';
  
  try {
    // 您的實際邏輯
    yourActualFunction();
    
    // 成功通知
    const duration = (new Date() - startTime) / 1000;
    sendSuccessNotification(duration, recipient);
    
  } catch (error) {
    // 失敗通知
    sendErrorAlert(error, recipient);
    throw error;
  }
}

function sendSuccessNotification(durationSeconds, recipient) {
  const subject = '✅ [Apps Script] 腳本執行成功';
  const body = `
【執行成功通知】

時間：${new Date().toLocaleString('zh-TW')}
耗時：${durationSeconds.toFixed(2)} 秒
腳本：${ScriptApp.getScriptId()}
  `.trim();

  GmailApp.sendEmail(recipient, subject, body);
}

function sendErrorAlert(error, recipient) {
  const subject = '⚠️ [Apps Script 警示] 腳本執行失敗';
  const body = `
【執行失敗通知】

時間：${new Date().toLocaleString('zh-TW')}
腳本：${ScriptApp.getScriptId()}

錯誤訊息：${error.message}

錯誤堆疊：
${error.stack}
  `.trim();

  GmailApp.sendEmail(recipient, subject, body);
}
```

---

## 📋 方法 4：記錄到 Google Sheet（執行日誌）

### 建立執行日誌試算表

```javascript
/**
 * 記錄執行狀態到 Google Sheet
 */
function logExecution(status, message, errorDetails) {
  const LOG_SHEET_ID = 'YOUR_LOG_SHEET_ID'; // 您的日誌試算表 ID
  const sheet = SpreadsheetApp.openById(LOG_SHEET_ID).getActiveSheet();
  
  sheet.appendRow([
    new Date(),
    status,  // 'SUCCESS' 或 'FAILED'
    message,
    errorDetails || '',
    ScriptApp.getScriptId()
  ]);
}

/**
 * 主函數 - 帶日誌記錄
 */
function mainWithLogging() {
  try {
    yourActualFunction();
    logExecution('SUCCESS', '執行完成', '');
  } catch (error) {
    logExecution('FAILED', error.message, error.stack);
    sendErrorAlert(error);  // 同時發送 Email
    throw error;
  }
}
```

### 日誌試算表欄位建議

| 時間 | 狀態 | 訊息 | 錯誤詳情 | 腳本ID |
|------|------|------|----------|--------|
| 2025-02-07 09:00:00 | SUCCESS | 執行完成 | | xxx |
| 2025-02-07 10:00:00 | FAILED | TypeError: ... | (堆疊) | xxx |

---

## 📧 方法 5：連續失敗多次才發送（避免騷擾）

```javascript
/**
 * 連續失敗 N 次才發送警示（避免每次失敗都發信）
 */
function mainWithSmartAlert() {
  const FAILURE_THRESHOLD = 3;  // 連續失敗 3 次才發送
  const cache = CacheService.getScriptCache();
  const failureCountKey = 'consecutive_failures';
  
  try {
    yourActualFunction();
    
    // 成功時重置失敗計數
    cache.put(failureCountKey, '0');
    
  } catch (error) {
    // 增加失敗計數
    let count = parseInt(cache.get(failureCountKey) || '0') + 1;
    cache.put(failureCountKey, count.toString());
    
    // 連續失敗達到門檻才發送
    if (count >= FAILURE_THRESHOLD) {
      sendErrorAlert(error, count);
      cache.put(failureCountKey, '0');  // 發送後重置
    }
    
    throw error;
  }
}

function sendErrorAlert(error, consecutiveFailures) {
  const recipient = 'your-email@company.com';
  const subject = `⚠️ [Apps Script] 連續失敗 ${consecutiveFailures} 次`;
  const body = `
連續失敗 ${consecutiveFailures} 次，請立即檢查！

時間：${new Date().toLocaleString('zh-TW')}
錯誤：${error.message}
  `.trim();

  GmailApp.sendEmail(recipient, subject, body);
}
```

---

## 📊 方法 6：Google Apps Script 執行儀表板

### 查看方式

1. 前往：https://script.google.com/
2. 點擊您的專案
3. 左側選單：**「執行作業」**
4. 可查看所有執行記錄

### 進階：使用 Google Cloud Logging（需設定）

- 需要啟用 Google Cloud 專案
- 可將日誌匯出到 BigQuery 或 Cloud Logging
- 適合進階監控需求

---

## 📱 方法 7：Slack / Teams 通知（如果公司有使用）

### Slack 範例

```javascript
function sendSlackAlert(message, isError) {
  const WEBHOOK_URL = 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL';
  
  const payload = {
    text: isError ? '⚠️ Apps Script 執行失敗' : '✅ Apps Script 執行成功',
    attachments: [{
      color: isError ? 'danger' : 'good',
      text: message
    }]
  };

  UrlFetchApp.fetch(WEBHOOK_URL, {
    method: 'post',
    contentType: 'application/json',
    payload: JSON.stringify(payload)
  });
}

// 在 catch 中呼叫
catch (error) {
  sendSlackAlert(`錯誤：${error.message}`, true);
  throw error;
}
```

---

## 🎯 推薦組合方案

### 基本監控（推薦）
1. ✅ **失敗時發送 Email**（方法 2）
2. ✅ 定期查看 **執行作業** 記錄

### 完整監控
1. ✅ **失敗時發送 Email**
2. ✅ **記錄到 Google Sheet**（執行日誌）
3. ✅ **成功時可選發送通知**（確認正常運行）

### 進階監控
1. ✅ 失敗時 Email + Slack
2. ✅ 連續失敗多次才發送（避免騷擾）
3. ✅ 執行日誌 + 簡單報表

---

## 📝 完整範例（可直接使用）

```javascript
// ========== 設定區 ==========
const ALERT_EMAIL = 'your-email@company.com';
const SEND_SUCCESS_EMAIL = false;  // 是否在成功時也發送（通常設 false）

// ========== 主函數 ==========
function mainWithMonitoring() {
  const startTime = new Date();
  
  try {
    // ===== 在這裡放入您的實際邏輯 =====
    yourActualFunction();
    // ==================================
    
    if (SEND_SUCCESS_EMAIL) {
      sendNotification('SUCCESS', `執行成功，耗時 ${((new Date() - startTime) / 1000).toFixed(1)} 秒`);
    }
    
  } catch (error) {
    sendNotification('FAILED', `錯誤：${error.message}\n\n堆疊：${error.stack}`);
    throw error;
  }
}

function sendNotification(status, message) {
  const subject = status === 'SUCCESS' 
    ? '✅ [Apps Script] 執行成功' 
    : '⚠️ [Apps Script] 執行失敗';
  
  const body = `
狀態：${status}
時間：${new Date().toLocaleString('zh-TW')}
腳本：${ScriptApp.getScriptId()}

${message}
  `.trim();

  GmailApp.sendEmail(ALERT_EMAIL, subject, body);
}

// ========== 您的實際函數 ==========
function yourActualFunction() {
  // 您的自動化邏輯
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  sheet.appendRow(['執行記錄', new Date()]);
}
```

### 設定觸發器

- 觸發函數改為：`mainWithMonitoring`
- 定時觸發：依需求設定（例如每天 9:00）

---

## ⚠️ 注意事項

1. **Gmail 配額**：每天約 100 封（一般帳號），Workspace 可能更多
2. **首次執行**：需要授權 Gmail 發信權限
3. **Email 可能進垃圾郵件**：可將發信地址加入通訊錄
4. **測試**：建議先手動執行一次，確認 Email 能正常收到
