# Forminator 防機器人快速檢查清單

## ✅ 立即實施（5 分鐘）

- [ ] **啟用 reCAPTCHA v3**
  - [ ] 前往 https://www.google.com/recaptcha/admin/create
  - [ ] 建立網站，選擇 reCAPTCHA v3
  - [ ] 複製 Site Key 和 Secret Key
  - [ ] Forminator → Settings → reCAPTCHA → 填入金鑰
  - [ ] 在表單中啟用 reCAPTCHA

- [ ] **啟用 Honeypot**
  - [ ] 編輯表單 → Settings → Behavior
  - [ ] 啟用「Enable Honeypot Protection」

## 🔒 進階防護（10 分鐘）

- [ ] **安裝 Wordfence Security**
  - [ ] WordPress 後台 → 外掛 → 新增
  - [ ] 搜尋「Wordfence Security」
  - [ ] 安裝並啟用
  - [ ] 完成基本設定

- [ ] **加入自訂驗證程式碼**
  - [ ] 將 `forminator-anti-spam-code.php` 內容加入 functions.php
  - [ ] 根據表單欄位調整程式碼
  - [ ] 測試表單提交

## 📊 監控設定（5 分鐘）

- [ ] **檢查表單提交記錄**
  - [ ] Forminator → Submissions
  - [ ] 檢查是否有異常模式
  - [ ] 記錄可疑 IP

- [ ] **設定日誌記錄**
  - [ ] 確認錯誤日誌功能正常
  - [ ] 定期檢查日誌檔案

## 🎯 長期維護

- [ ] **每週檢查**
  - [ ] 查看表單提交記錄
  - [ ] 檢查是否有新的機器人模式
  - [ ] 更新 IP 黑名單（如需要）

- [ ] **每月檢查**
  - [ ] 更新外掛版本
  - [ ] 檢查防護效果
  - [ ] 調整防護策略

## 🐛 問題排除

如果仍然有機器人通過：

1. [ ] 檢查 reCAPTCHA 是否正確啟用
2. [ ] 確認所有防護機制都已啟用
3. [ ] 檢查是否有繞過機制
4. [ ] 考慮使用多層防護
5. [ ] 聯繫 Forminator 支援

## 📝 記錄

- [ ] 記錄實施日期：___________
- [ ] 記錄實施人員：___________
- [ ] 記錄測試結果：___________
