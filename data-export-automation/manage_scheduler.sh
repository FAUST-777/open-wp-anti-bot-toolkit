#!/bin/zsh
# 管理資料庫自動匯出排程

PLIST_NAME="com.dbexport.automation"
PLIST_FILE="$HOME/Library/LaunchAgents/${PLIST_NAME}.plist"

echo "📋 資料庫自動匯出排程管理"
echo "================================"
echo ""
echo "請選擇操作："
echo "1) 查看排程狀態"
echo "2) 啟動排程"
echo "3) 停止排程"
echo "4) 重新載入排程"
echo "5) 刪除排程"
echo "6) 查看執行日誌"
read -p "請選擇 (1-6): " choice

case $choice in
    1)
        echo ""
        echo "📊 排程狀態："
        if launchctl list | grep -q "$PLIST_NAME"; then
            echo "✅ 排程正在運行"
            launchctl list | grep "$PLIST_NAME"
        else
            echo "❌ 排程未運行"
        fi
        echo ""
        if [ -f "$PLIST_FILE" ]; then
            echo "📄 排程檔案: $PLIST_FILE"
            echo "排程設定："
            plutil -p "$PLIST_FILE" | grep -A 10 "StartCalendarInterval\|StartInterval"
        else
            echo "❌ 找不到排程檔案"
        fi
        ;;
    2)
        echo ""
        echo "🚀 啟動排程..."
        if [ -f "$PLIST_FILE" ]; then
            launchctl load "$PLIST_FILE"
            echo "✅ 排程已啟動"
        else
            echo "❌ 找不到排程檔案，請先執行 setup_scheduler.sh"
        fi
        ;;
    3)
        echo ""
        echo "⏸️  停止排程..."
        launchctl unload "$PLIST_FILE" 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✅ 排程已停止"
        else
            echo "⚠️  排程可能本來就未運行"
        fi
        ;;
    4)
        echo ""
        echo "🔄 重新載入排程..."
        launchctl unload "$PLIST_FILE" 2>/dev/null
        launchctl load "$PLIST_FILE"
        echo "✅ 排程已重新載入"
        ;;
    5)
        echo ""
        echo "🗑️  刪除排程..."
        launchctl unload "$PLIST_FILE" 2>/dev/null
        rm -f "$PLIST_FILE"
        echo "✅ 排程已刪除"
        ;;
    6)
        echo ""
        SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
        LOG_FILE="$SCRIPT_DIR/db_export.log"
        ERROR_LOG="$SCRIPT_DIR/db_export_error.log"
        
        echo "📄 執行日誌："
        if [ -f "$LOG_FILE" ]; then
            echo "--- 標準輸出 ---"
            tail -20 "$LOG_FILE"
        else
            echo "⚠️  找不到日誌檔案"
        fi
        
        echo ""
        echo "📄 錯誤日誌："
        if [ -f "$ERROR_LOG" ]; then
            echo "--- 錯誤輸出 ---"
            tail -20 "$ERROR_LOG"
        else
            echo "✅ 沒有錯誤記錄"
        fi
        ;;
    *)
        echo "❌ 無效的選擇"
        exit 1
        ;;
esac
