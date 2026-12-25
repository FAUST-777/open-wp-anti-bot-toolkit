/**
 * Google Apps Script for Forminator Integration
 * 
 * 專為「官網免費諮詢名單」工作表設計
 * 
 * 欄位對應：
 * - 姓名(必填) ← name-1
 * - 聯絡電話(必填) ← phone-1
 * - 電子信箱(必填) ← email-1
 * - LINE_ID ← name-3
 * - 公司/商店名稱(選填) ← name-2
 * - 希望聯絡時間 ← checkbox-1
 * - 其他需求與意見 ← textarea-1
 * - 日期 ← TIMESTAMP (自動填入當前時間)
 */

// ============ 設定區域 ============

// Google Sheets 工作表名稱
const SHEET_NAME = '官網免費諮詢名單';

// 標題列在第幾列
const HEADER_ROW = 1;

// ============ 欄位對應表 ============
// Google Sheets 欄位名稱 → Forminator 欄位名稱
const FIELD_MAPPING = {
  '姓名(必填)': 'name-1',
  '聯絡電話(必填)': 'phone-1',
  '電子信箱(必填)': 'email-1',
  'LINE_ID': 'name-3',
  '公司/商店名稱(選填)': 'name-2',
  '希望聯絡時間': 'checkbox-1',
  '其他需求與意見': 'textarea-1',
  '日期': 'TIMESTAMP',  // 特殊欄位：自動填入當前時間
};

// ============ 主要處理函數 ============

/**
 * 處理來自 Forminator Webhook 的 POST 請求
 */
function doPost(e) {
  try {
    // 檢查參數是否存在
    if (!e) {
      Logger.log('錯誤：doPost 函數未接收到參數');
      return createErrorResponse('Webhook 未接收到資料');
    }
    
    // 記錄接收到的原始資料（用於除錯）
    Logger.log('接收到的資料類型：' + typeof e);
    Logger.log('e.postData：' + JSON.stringify(e.postData || 'undefined'));
    Logger.log('e.parameter：' + JSON.stringify(e.parameter || 'undefined'));
    
    // 解析傳入的資料（處理多種格式）
    let data = {};
    
    // 方式 1：JSON 格式（e.postData.contents）
    if (e.postData && e.postData.contents) {
      Logger.log('使用方式 1：JSON 格式');
      try {
        data = JSON.parse(e.postData.contents);
        Logger.log('解析 JSON 成功：' + JSON.stringify(data));
      } catch (parseError) {
        Logger.log('JSON 解析失敗，嘗試表單格式');
        // 如果不是 JSON，嘗試解析為表單資料
        data = parseFormData(e.postData.contents);
      }
    }
    // 方式 2：表單參數格式（e.parameter）
    else if (e.parameter && Object.keys(e.parameter).length > 0) {
      Logger.log('使用方式 2：表單參數格式');
      data = e.parameter;
      Logger.log('使用 parameter 資料：' + JSON.stringify(data));
    }
    // 方式 3：直接是物件
    else if (e && typeof e === 'object') {
      Logger.log('使用方式 3：直接物件格式');
      data = e;
    }
    else {
      Logger.log('無法識別的資料格式，e 的內容：' + JSON.stringify(e));
      return createErrorResponse('無法識別的資料格式');
    }
    
    // 取得工作表
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    
    if (!sheet) {
      return createErrorResponse('找不到指定的工作表：' + SHEET_NAME);
    }
    
    // 提取表單資料
    const formData = extractFormData(data);
    
    // 取得現有的標題列（Google Sheets 已經有固定欄位結構）
    const headers = getExistingHeaders(sheet);
    
    if (!headers || headers.length === 0) {
      return createErrorResponse('找不到標題列，請確認工作表格式是否正確');
    }
    
    // 建立資料列（按照現有的欄位順序）
    const rowData = createRowData(headers, formData);
    
    // 寫入資料（追加到最後一行）
    sheet.appendRow(rowData);
    
    return createSuccessResponse('資料已成功寫入 Google Sheets');
    
  } catch (error) {
    Logger.log('錯誤：' + error.toString());
    Logger.log('堆疊追蹤：' + error.stack);
    
    return createErrorResponse('處理資料時發生錯誤：' + error.toString());
  }
}

/**
 * 處理 GET 請求（用於測試）
 */
function doGet(e) {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
  let headers = [];
  
  if (sheet && sheet.getLastRow() >= HEADER_ROW) {
    headers = getExistingHeaders(sheet);
  }
  
  return ContentService
    .createTextOutput(JSON.stringify({
      success: true,
      message: 'Webhook 端點已啟用',
      instructions: '請使用 POST 方法從 Forminator 發送資料',
      sheetName: SHEET_NAME,
      headers: headers,
      fieldMapping: FIELD_MAPPING
    }))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * 從原始資料中提取表單資料
 */
function extractFormData(data) {
  Logger.log('extractFormData 接收到的資料：' + JSON.stringify(data));
  
  // 方式 1：資料在 data.data 中
  if (data.data && typeof data.data === 'object') {
    Logger.log('使用 data.data 格式');
    return data.data;
  }
  
  // 方式 2：資料直接在根層級
  if (typeof data === 'object' && data !== null) {
    Logger.log('使用根層級資料格式');
    const formData = {};
    for (let key in data) {
      // 過濾掉非表單欄位的系統屬性
      if (!['timestamp', 'ip_address', 'submission_id', 'form_id', 'date_created', 'time', 'date'].includes(key)) {
        formData[key] = data[key];
      }
    }
    Logger.log('提取的表單資料：' + JSON.stringify(formData));
    return formData;
  }
  
  Logger.log('無法提取表單資料，返回空物件');
  return {};
}

/**
 * 取得現有的標題列（不建立新的）
 */
function getExistingHeaders(sheet) {
  if (sheet.getLastRow() < HEADER_ROW) {
    return [];
  }
  
  // 取得第一列的所有欄位（最多到 O 欄，也就是第 15 欄）
  const maxColumns = 15; // A~O
  const headerRange = sheet.getRange(HEADER_ROW, 1, 1, maxColumns);
  const headers = headerRange.getValues()[0];
  
  // 過濾掉空白欄位
  return headers.filter(h => h !== '' && h !== null);
}

/**
 * 建立資料列（按照現有的標題列順序）
 */
function createRowData(headers, formData) {
  const rowData = [];
  const now = new Date();
  
  for (let header of headers) {
    // 移除可能的空白字元
    const cleanHeader = header.toString().trim();
    
    // 取得對應的 Forminator 欄位名稱
    const forminatorField = FIELD_MAPPING[cleanHeader];
    
    if (!forminatorField) {
      // 如果沒有對應，填入空值
      rowData.push('');
      continue;
    }
    
    // 處理特殊欄位
    if (forminatorField === 'TIMESTAMP') {
      rowData.push(now);
    } else {
      // 取得 Forminator 欄位的值
      let value = formData[forminatorField] || '';
      
      // 處理陣列（例如 checkbox-1 可能是多選）
      if (Array.isArray(value)) {
        value = value.join(', ');
      }
      
      // 處理物件
      if (typeof value === 'object' && value !== null) {
        value = JSON.stringify(value);
      }
      
      rowData.push(value);
    }
  }
  
  return rowData;
}

/**
 * 解析表單資料
 */
function parseFormData(formDataString) {
  const params = {};
  const pairs = formDataString.split('&');
  
  for (let pair of pairs) {
    const [key, value] = pair.split('=');
    if (key && value) {
      params[decodeURIComponent(key)] = decodeURIComponent(value);
    }
  }
  
  return params;
}

/**
 * 建立成功回應
 */
function createSuccessResponse(message) {
  return ContentService
    .createTextOutput(JSON.stringify({
      success: true,
      message: message,
      timestamp: new Date().toISOString()
    }))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * 建立錯誤回應
 */
function createErrorResponse(errorMessage) {
  return ContentService
    .createTextOutput(JSON.stringify({
      success: false,
      error: errorMessage,
      timestamp: new Date().toISOString()
    }))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * 測試函數
 */
function test() {
  const testData = {
    postData: {
      contents: JSON.stringify({
        data: {
          'name-1': '張三',
          'phone-1': '0912345678',
          'email-1': 'test@example.com',
          'name-3': 'line123',
          'name-2': '測試公司',
          'checkbox-1': ['上午', '下午'],
          'textarea-1': '這是一筆測試資料'
        }
      })
    }
  };
  
  const result = doPost(testData);
  Logger.log('測試結果：');
  Logger.log(result.getContent());
}


