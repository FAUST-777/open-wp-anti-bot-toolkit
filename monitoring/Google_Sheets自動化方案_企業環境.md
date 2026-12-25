# Google Sheets 自動化方案（企業環境）

## 🎯 問題背景

- 公司使用 Google Workspace（Google Suite）
- 有資安設定，外部人員無法查看公司內部 Google Sheets
- 需要透過您的公司帳號進行自動化操作
- 避免被資安政策阻擋

---

## 📋 方案 1：Google Apps Script (GAS) - 最推薦 ⭐⭐⭐⭐⭐

### 優點：
- ✅ **最簡單**：直接在 Google Sheets 中執行
- ✅ **使用您的帳號權限**：自動以您的身份執行
- ✅ **不需要額外設定**：不需要 API 金鑰或 OAuth
- ✅ **完全免費**
- ✅ **不會被資安政策阻擋**：因為是透過您的帳號執行

### 缺點：
- ⚠️ 需要手動觸發或設定定時觸發
- ⚠️ 執行時間有限制（6 分鐘）

### 實作方式：

#### 方式 A：直接在 Google Sheets 中撰寫
1. 開啟您的 Google Sheets
2. 點擊：**擴充功能 → Apps Script**
3. 撰寫程式碼（使用您的帳號權限）
4. 儲存並執行

#### 方式 B：使用 Apps Script API（從外部程式呼叫）
```javascript
// 從外部程式呼叫 Apps Script
const scriptId = 'YOUR_SCRIPT_ID';
const url = `https://script.googleapis.com/v1/scripts/${scriptId}:run`;

// 使用 OAuth 2.0 授權（您的帳號）
const response = await fetch(url, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${accessToken}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    function: 'myFunction',
    parameters: []
  })
});
```

### 適用場景：
- 定期更新資料
- 資料處理和轉換
- 自動發送 Email
- 與其他 Google 服務整合

---

## 📋 方案 2：OAuth 2.0 授權流程 - 推薦 ⭐⭐⭐⭐

### 優點：
- ✅ **使用您的帳號權限**：透過 OAuth 授權
- ✅ **可以從外部程式操作**：不限制在 Google Sheets 內
- ✅ **安全性高**：需要您手動授權
- ✅ **不會被資安政策阻擋**：因為是您的授權

### 缺點：
- ⚠️ 需要設定 OAuth 2.0
- ⚠️ 需要處理 Token 刷新
- ⚠️ 初次設定較複雜

### 實作步驟：

#### 1. 在 Google Cloud Console 建立專案
1. 前往：https://console.cloud.google.com/
2. 建立新專案或選擇現有專案
3. 啟用 **Google Sheets API**

#### 2. 建立 OAuth 2.0 憑證
1. 前往：**API 和服務 → 憑證**
2. 建立 **OAuth 2.0 用戶端 ID**
3. 應用程式類型：**桌面應用程式** 或 **網頁應用程式**
4. 下載憑證檔案

#### 3. 使用 Python 範例：
```python
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os

# OAuth 2.0 範圍
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def get_credentials():
    """取得 OAuth 2.0 憑證（使用您的帳號）"""
    creds = None
    
    # 檢查是否有已儲存的憑證
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # 如果沒有憑證或已過期，重新授權
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)  # 會開啟瀏覽器讓您授權
        
        # 儲存憑證供下次使用
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return creds

# 使用
credentials = get_credentials()
service = build('sheets', 'v4', credentials=credentials)
```

### 適用場景：
- 從外部系統（Python、Node.js 等）操作 Google Sheets
- 需要程式化自動化
- 與其他系統整合

---

## 📋 方案 3：Service Account + 網域範圍委派 - 進階 ⭐⭐⭐

### 優點：
- ✅ **不需要手動授權**：自動執行
- ✅ **適合長期自動化**：不需要 Token 刷新
- ✅ **可以模擬用戶**：透過網域範圍委派

### 缺點：
- ⚠️ **需要管理員權限**：需要 IT 管理員協助設定
- ⚠️ **設定複雜**：需要多個步驟
- ⚠️ **安全性考量**：需要謹慎管理

### 實作步驟：

#### 1. 建立 Service Account
1. 在 Google Cloud Console 建立 Service Account
2. 下載 JSON 金鑰檔案

#### 2. 設定網域範圍委派（需要管理員）
1. 管理員需要在 Google Admin Console 授權
2. 授權 Service Account 可以模擬您的帳號

#### 3. 使用範例：
```python
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Service Account 憑證
SERVICE_ACCOUNT_FILE = 'service-account-key.json'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SUBJECT = 'your-email@company.com'  # 您的公司帳號

# 建立憑證（模擬您的帳號）
credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES,
    subject=SUBJECT  # 模擬您的帳號
)

service = build('sheets', 'v4', credentials=credentials)
```

### 適用場景：
- 需要完全自動化（不需要人工介入）
- 伺服器端自動化
- 大量資料處理

---

## 📋 方案 4：Google Apps Script Web App - 簡單 ⭐⭐⭐⭐

### 優點：
- ✅ **使用您的帳號權限**：在 Apps Script 中執行
- ✅ **可以從外部呼叫**：透過 HTTP 請求
- ✅ **設定簡單**：不需要複雜的 OAuth
- ✅ **不會被資安政策阻擋**

### 缺點：
- ⚠️ 需要將 Apps Script 部署為 Web App
- ⚠️ 需要處理安全性（誰可以呼叫）

### 實作步驟：

#### 1. 建立 Apps Script
```javascript
// 在 Google Apps Script 中
function doPost(e) {
  // 處理 POST 請求
  const data = JSON.parse(e.postData.contents);
  
  // 操作 Google Sheets
  const sheet = SpreadsheetApp.openById('SHEET_ID').getActiveSheet();
  sheet.appendRow([data.name, data.email, data.phone]);
  
  return ContentService.createTextOutput(JSON.stringify({success: true}));
}

function doGet(e) {
  // 處理 GET 請求
  const sheet = SpreadsheetApp.openById('SHEET_ID').getActiveSheet();
  const data = sheet.getDataRange().getValues();
  
  return ContentService.createTextOutput(JSON.stringify(data));
}
```

#### 2. 部署為 Web App
1. 點擊：**部署 → 新增部署作業**
2. 類型：**網頁應用程式**
3. 執行身份：**我**（使用您的帳號）
4. 存取權限：**只有我** 或 **任何人**（根據需求）
5. 取得 Web App URL

#### 3. 從外部呼叫
```python
import requests

web_app_url = 'https://script.google.com/macros/s/YOUR_SCRIPT_ID/exec'

# 發送資料
response = requests.post(web_app_url, json={
    'name': 'John',
    'email': 'john@example.com',
    'phone': '1234567890'
})
```

### 適用場景：
- 從外部系統寫入 Google Sheets
- 簡單的 API 整合
- 不需要複雜的 OAuth 設定

---

## 📋 方案 5：Google Apps Script + 定時觸發器 - 最簡單 ⭐⭐⭐⭐⭐

### 優點：
- ✅ **完全自動化**：定時執行
- ✅ **使用您的帳號權限**：自動以您的身份執行
- ✅ **設定最簡單**：不需要外部程式
- ✅ **完全免費**

### 實作方式：

#### 1. 在 Google Sheets 中建立 Apps Script
```javascript
function updateSheet() {
  // 您的自動化邏輯
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  
  // 例如：從資料庫或其他來源取得資料
  // 然後寫入 Google Sheets
  
  sheet.appendRow(['新資料', new Date()]);
}
```

#### 2. 設定定時觸發器
1. 在 Apps Script 編輯器中
2. 點擊：**觸發條件 → 新增觸發條件**
3. 選擇函數：`updateSheet`
4. 事件來源：**時間驅動**
5. 時間型觸發條件類型：**每天定時觸發** 或 **每小時定時觸發**
6. 時間：選擇執行時間
7. 儲存

### 適用場景：
- 定期更新資料
- 每日/每小時自動化任務
- 不需要即時處理的任務

---

## 🎯 方案比較表

| 方案 | 難度 | 需要管理員 | 自動化程度 | 適用場景 |
|------|------|-----------|-----------|---------|
| **Apps Script (直接)** | ⭐ | ❌ | ⭐⭐⭐ | 簡單自動化 |
| **Apps Script + 定時觸發** | ⭐ | ❌ | ⭐⭐⭐⭐⭐ | 定期自動化 |
| **Apps Script Web App** | ⭐⭐ | ❌ | ⭐⭐⭐⭐ | 外部系統整合 |
| **OAuth 2.0** | ⭐⭐⭐ | ❌ | ⭐⭐⭐⭐ | 外部程式操作 |
| **Service Account** | ⭐⭐⭐⭐ | ✅ | ⭐⭐⭐⭐⭐ | 完全自動化 |

---

## 💡 推薦方案（依需求）

### 如果您只需要簡單的自動化：
→ **方案 1：Google Apps Script（直接執行）**

### 如果需要定期自動執行：
→ **方案 5：Apps Script + 定時觸發器**

### 如果需要從外部程式操作：
→ **方案 2：OAuth 2.0** 或 **方案 4：Apps Script Web App**

### 如果需要完全自動化（不需要人工介入）：
→ **方案 3：Service Account**（需要管理員協助）

---

## 🔒 資安注意事項

1. **使用您的帳號權限**：所有方案都使用您的帳號，符合資安政策
2. **不要分享憑證**：OAuth Token 和 Service Account 金鑰要妥善保管
3. **限制存取範圍**：只授權必要的權限
4. **定期檢查授權**：定期檢查已授權的應用程式

---

## 📝 需要協助？

請告訴我：
1. 您的自動化需求（例如：定期更新資料、從外部系統寫入等）
2. 是否需要定時執行
3. 是否需要從外部程式操作

我可以提供更詳細的實作步驟和程式碼範例。
