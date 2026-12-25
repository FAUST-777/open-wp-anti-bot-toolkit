# VPN 檢查功能說明

## 🎯 功能說明

資料庫匯出腳本現在會**自動檢查 VPN 連線狀態**，確保在連線資料庫前 VPN 已開啟。

## ✅ 已整合的功能

- ✅ 自動檢查 VPN 連線狀態
- ✅ 多種檢查方法（介面、路由、進程、主機）
- ✅ 可設定等待時間（如果 VPN 未連線）
- ✅ 詳細的日誌記錄

## ⚙️ 設定選項

編輯 `db_export_automation.py`，找到以下設定：

```python
# VPN 檢查設定
CHECK_VPN = True  # 是否檢查 VPN（設為 False 可跳過檢查）
VPN_CHECK_METHODS = ['interface', 'route', 'process']  # VPN 檢查方法
VPN_WAIT_TIME = 60  # 如果 VPN 未連線，等待時間（秒），0 表示不等待直接退出
VPN_CHECK_HOST = None  # 可選：指定資料庫主機名稱用於檢查 VPN
```

### 設定說明

| 參數 | 說明 | 選項 |
|------|------|------|
| `CHECK_VPN` | 是否啟用 VPN 檢查 | `True` / `False` |
| `VPN_CHECK_METHODS` | 檢查方法 | `['interface']` - 檢查網路介面<br>`['route']` - 檢查路由表<br>`['process']` - 檢查 VPN 進程<br>`['host']` - 檢查主機解析<br>可組合多種方法 |
| `VPN_WAIT_TIME` | 等待時間（秒） | `0` - 不等待，直接退出<br>`60` - 等待 60 秒後重新檢查<br>`300` - 等待 5 分鐘 |
| `VPN_CHECK_HOST` | 主機檢查 | `None` - 使用資料庫主機<br>`'your-vpn-host.com'` - 指定主機 |

## 🔍 檢查方法說明

### 1. 介面檢查（interface）
檢查系統是否有 VPN 相關的網路介面（如 `utun`, `ppp`, `ipsec` 等）

**優點：** 快速、準確  
**缺點：** 某些 VPN 可能不會建立明顯的介面

### 2. 路由檢查（route）
檢查路由表中是否有 VPN 相關的路由

**優點：** 能偵測到大部分 VPN  
**缺點：** 可能誤判某些網路設定

### 3. 進程檢查（process）
檢查是否有 VPN 相關的進程在運行

**優點：** 能確認 VPN 應用程式是否運行  
**缺點：** 進程存在不代表已連線

### 4. 主機檢查（host）
嘗試解析資料庫主機名稱，如果無法解析可能表示 VPN 未連線

**優點：** 最直接，確認能否連到目標主機  
**缺點：** 需要知道資料庫主機名稱

## 📝 使用範例

### 範例 1：基本設定（推薦）

```python
CHECK_VPN = True
VPN_CHECK_METHODS = ['interface', 'route', 'process']
VPN_WAIT_TIME = 60
VPN_CHECK_HOST = None
```

**行為：**
- 使用三種方法檢查 VPN
- 如果未連線，等待 60 秒後重新檢查
- 如果仍無法連線，退出程式

### 範例 2：嚴格檢查（使用主機解析）

```python
CHECK_VPN = True
VPN_CHECK_METHODS = ['interface', 'host']
VPN_WAIT_TIME = 120
VPN_CHECK_HOST = 'your-database-host.com'
```

**行為：**
- 檢查網路介面和主機解析
- 等待 2 分鐘後重新檢查
- 確認能否解析資料庫主機

### 範例 3：跳過 VPN 檢查

```python
CHECK_VPN = False
```

**行為：**
- 不檢查 VPN，直接嘗試連線資料庫
- 適用於不需要 VPN 的環境

## 🧪 測試 VPN 檢查

可以單獨測試 VPN 檢查功能：

```bash
python3 check_vpn.py
```

這會顯示：
- ✅ VPN 已連線（如果偵測到）
- ❌ VPN 未連線（如果未偵測到）

## 📊 執行流程

```
1. 啟動腳本
   ↓
2. 檢查 VPN 連線狀態
   ↓
3a. VPN 已連線 → 繼續執行
   ↓
3b. VPN 未連線 → 等待指定時間
   ↓
4. 重新檢查 VPN
   ↓
5a. VPN 已連線 → 繼續執行
   ↓
5b. VPN 仍未連線 → 退出程式
   ↓
6. 連線資料庫並執行查詢
```

## 🐛 疑難排解

### 問題 1：VPN 已連線但檢查失敗

**解決方案：**
1. 嘗試不同的檢查方法：
```python
VPN_CHECK_METHODS = ['host']  # 只使用主機檢查
VPN_CHECK_HOST = 'your-database-host.com'
```

2. 增加等待時間：
```python
VPN_WAIT_TIME = 120  # 等待 2 分鐘
```

### 問題 2：誤判 VPN 未連線

**解決方案：**
1. 使用主機檢查方法：
```python
VPN_CHECK_METHODS = ['host']
VPN_CHECK_HOST = config.get('host')  # 使用資料庫主機
```

2. 關閉 VPN 檢查（如果確定不需要）：
```python
CHECK_VPN = False
```

### 問題 3：VPN 檢查太慢

**解決方案：**
只使用最快的檢查方法：
```python
VPN_CHECK_METHODS = ['interface']  # 只檢查介面
VPN_WAIT_TIME = 0  # 不等待，直接退出
```

## 💡 建議設定

根據您的 VPN 類型選擇最適合的設定：

| VPN 類型 | 建議設定 |
|---------|---------|
| OpenVPN | `['interface', 'process']` |
| IPSec | `['interface', 'route']` |
| WireGuard | `['interface', 'process']` |
| 商業 VPN（NordVPN, ExpressVPN 等） | `['process', 'host']` |
| 不確定 | `['interface', 'route', 'process']` |

## 📝 日誌範例

### VPN 已連線
```
[2024-12-16 14:30:22] [INFO] 🔍 檢查 VPN 連線狀態...
[2024-12-16 14:30:22] [INFO] ✅ VPN 已連線（介面: utun0）
[2024-12-16 14:30:22] [INFO] 🔌 正在連線資料庫...
```

### VPN 未連線（等待後成功）
```
[2024-12-16 14:30:22] [INFO] 🔍 檢查 VPN 連線狀態...
[2024-12-16 14:30:22] [WARNING] ⚠️  VPN 未連線。檢查結果: ...
[2024-12-16 14:30:22] [INFO] ⏳ 等待 60 秒後重新檢查...
[2024-12-16 14:31:22] [INFO] ✅ VPN 已連線（介面: utun0）
```

### VPN 未連線（等待後仍失敗）
```
[2024-12-16 14:30:22] [INFO] 🔍 檢查 VPN 連線狀態...
[2024-12-16 14:30:22] [WARNING] ⚠️  VPN 未連線。檢查結果: ...
[2024-12-16 14:30:22] [INFO] ⏳ 等待 60 秒後重新檢查...
[2024-12-16 14:31:22] [WARNING] ⚠️  VPN 未連線。檢查結果: ...
[2024-12-16 14:31:22] [ERROR] ❌ VPN 未連線，無法繼續執行
[2024-12-16 14:31:22] [INFO] 💡 請先連線 VPN 後再執行此腳本
```
