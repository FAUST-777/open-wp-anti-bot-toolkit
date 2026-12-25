# DBeaver 記憶體設定說明

## 📍 找到設定檔位置

### macOS
```
/Applications/DBeaver.app/Contents/Eclipse/dbeaver.ini
```

或使用 Finder：
1. 找到 DBeaver.app
2. 右鍵 → 「顯示套件內容」
3. 進入 `Contents/Eclipse/`
4. 找到 `dbeaver.ini` 檔案

### Windows
```
C:\Users\你的使用者名稱\AppData\Roaming\DBeaver\dbeaver.ini
```

## 🔧 修改設定

編輯 `dbeaver.ini` 檔案，找到以下行：

```
-Xms512m
-Xmx2048m
```

修改為（根據您的電腦記憶體調整）：

```
-Xms1024m
-Xmx4096m
```

或更大（如果您的電腦有足夠記憶體）：

```
-Xms2048m
-Xmx8192m
```

## ⚠️ 注意事項

- `-Xms` = 初始記憶體大小
- `-Xmx` = 最大記憶體大小
- 建議不要超過您電腦總記憶體的 50%
- 修改後需要**重新啟動 DBeaver** 才會生效

## 💡 限制

這個方法只是增加記憶體，如果資料量真的非常大，還是可能遇到問題。
建議搭配其他方法使用。
