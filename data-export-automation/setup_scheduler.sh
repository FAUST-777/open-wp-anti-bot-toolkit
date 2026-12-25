#!/bin/zsh
# 設定資料庫自動匯出排程腳本

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SCRIPT_PATH="$SCRIPT_DIR/db_export_automation.py"
PYTHON_PATH=$(which python3)

echo "🚀 設定資料庫自動匯出排程"
echo "================================"

# 檢查 Python 腳本是否存在
if [ ! -f "$SCRIPT_PATH" ]; then
    echo "❌ 找不到腳本: $SCRIPT_PATH"
    exit 1
fi

# 檢查 Python
if [ -z "$PYTHON_PATH" ]; then
    echo "❌ 找不到 python3，請先安裝 Python"
    exit 1
fi

echo "✅ Python 路徑: $PYTHON_PATH"
echo "✅ 腳本路徑: $SCRIPT_PATH"

# 詢問排程時間
echo ""
echo "請選擇執行頻率："
echo "1) 每天凌晨 2:00"
echo "2) 每天上午 9:00"
echo "3) 每小時執行"
echo "4) 每 6 小時執行"
echo "5) 自訂時間"
read -p "請選擇 (1-5): " choice

case $choice in
    1)
        HOUR=2
        MINUTE=0
        INTERVAL="daily"
        ;;
    2)
        HOUR=9
        MINUTE=0
        INTERVAL="daily"
        ;;
    3)
        INTERVAL="hourly"
        ;;
    4)
        INTERVAL="6hours"
        ;;
    5)
        read -p "請輸入小時 (0-23): " HOUR
        read -p "請輸入分鐘 (0-59): " MINUTE
        INTERVAL="daily"
        ;;
    *)
        echo "❌ 無效的選擇"
        exit 1
        ;;
esac

# 建立 LaunchAgent plist 檔案
PLIST_NAME="com.dbexport.automation"
PLIST_FILE="$HOME/Library/LaunchAgents/${PLIST_NAME}.plist"

# 建立 plist 內容
cat > "$PLIST_FILE" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${PLIST_NAME}</string>
    <key>ProgramArguments</key>
    <array>
        <string>${PYTHON_PATH}</string>
        <string>${SCRIPT_PATH}</string>
    </array>
    <key>WorkingDirectory</key>
    <string>${SCRIPT_DIR}</string>
EOF

# 根據選擇的頻率設定排程
if [ "$INTERVAL" = "hourly" ]; then
    cat >> "$PLIST_FILE" <<EOF
    <key>StartInterval</key>
    <integer>3600</integer>
EOF
elif [ "$INTERVAL" = "6hours" ]; then
    cat >> "$PLIST_FILE" <<EOF
    <key>StartInterval</key>
    <integer>21600</integer>
EOF
else
    cat >> "$PLIST_FILE" <<EOF
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>${HOUR}</integer>
        <key>Minute</key>
        <integer>${MINUTE}</integer>
    </dict>
EOF
fi

# 完成 plist 檔案
cat >> "$PLIST_FILE" <<EOF
    <key>StandardOutPath</key>
    <string>${SCRIPT_DIR}/db_export.log</string>
    <key>StandardErrorPath</key>
    <string>${SCRIPT_DIR}/db_export_error.log</string>
    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
EOF

echo ""
echo "✅ 排程檔案已建立: $PLIST_FILE"

# 載入排程
echo ""
echo "正在載入排程..."
launchctl unload "$PLIST_FILE" 2>/dev/null
launchctl load "$PLIST_FILE"

if [ $? -eq 0 ]; then
    echo "✅ 排程已成功載入！"
    echo ""
    echo "📋 排程資訊："
    echo "   執行頻率: $INTERVAL"
    if [ "$INTERVAL" = "daily" ]; then
        echo "   執行時間: ${HOUR}:${MINUTE}"
    elif [ "$INTERVAL" = "hourly" ]; then
        echo "   每小時執行一次"
    elif [ "$INTERVAL" = "6hours" ]; then
        echo "   每 6 小時執行一次"
    fi
    echo "   日誌檔案: ${SCRIPT_DIR}/db_export.log"
    echo ""
    echo "📝 管理指令："
    echo "   查看狀態: launchctl list | grep ${PLIST_NAME}"
    echo "   停止排程: launchctl unload $PLIST_FILE"
    echo "   啟動排程: launchctl load $PLIST_FILE"
    echo "   查看日誌: tail -f ${SCRIPT_DIR}/db_export.log"
else
    echo "❌ 排程載入失敗"
    exit 1
fi
