#!/usr/bin/env python3
"""
資料庫自動匯出腳本（支援 PostgreSQL 和 MySQL）
使用此腳本可以定期執行 SQL 查詢並匯出為 CSV
"""

import os
import sys
import csv
from datetime import datetime
from pathlib import Path
import json
import subprocess
import re
import time

# 根據資料庫類型匯入對應的套件
DB_TYPE = os.getenv('DB_TYPE', 'mysql').lower()  # 'mysql' 或 'postgresql'

# 嘗試匯入 MySQL 套件
try:
    import pymysql
    from pymysql.cursors import DictCursor
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

# 嘗試匯入 PostgreSQL 套件
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

# ============================================
# 設定區域（請填入您的連線資訊）
# ============================================

# 資料庫類型設定（'mysql' 或 'postgresql'）
# 也可以透過環境變數設定：export DB_TYPE='mysql'
DB_TYPE_CONFIG = os.getenv('DB_TYPE', 'mysql').lower()

# 方式 1：直接在這裡填入（不建議，但方便測試）
# MySQL 設定範例
DB_CONFIG = {
    'host': os.getenv('DB_HOST', ''),                    # 資料庫主機
    'port': 3306,                              # MySQL 預設連接埠
    'database': 'OP_buy_DB',                       # 資料庫名稱（從 SQL 查詢推測）
    'user': os.getenv('DB_USER', ''),            # 使用者名稱
    'password': os.getenv('DB_PASSWORD', '')  # 密碼
}

# 方式 2：從環境變數讀取（推薦，更安全）
# 在終端機執行：export DB_PASSWORD='your_password'
# 或在 .env 檔案中設定
DB_CONFIG_FROM_ENV = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306 if DB_TYPE_CONFIG == 'mysql' else 5432)),
    'database': os.getenv('DB_NAME', ''),
    'user': os.getenv('DB_USER', ''),
    'password': os.getenv('DB_PASSWORD', '')
}

# SQL 查詢範本（按月份查詢時會自動替換日期範圍）
# 注意：使用 {start_date} 和 {end_date} 作為佔位符，腳本會自動替換
SQL_QUERY_TEMPLATE = """
SELECT
        oli.name
FROM
    OP_buy_DB.order_list_item AS oli
JOIN
    OP_buy_DB.order_list AS ol ON oli.order_list_id = ol.id
JOIN
    OP_buy_DB.`member` AS m ON ol.member_id = m.id
WHERE
    oli.created_at >= '{start_date}'
AND
    oli.created_at <= '{end_date}'
AND
    (
        (m.email IS NOT NULL AND m.email != '')
        OR
        (m.phone IS NOT NULL AND m.phone REGEXP '^[0-9]+$')
    )
ORDER BY oli.id ASC;
"""

# 匯出設定
EXPORT_DIR = Path('~/Downloads/2025_MKT_AD_data')  # 匯出目錄
EXPORT_DIR.mkdir(parents=True, exist_ok=True)  # 自動建立目錄（包含父目錄）
STATUS_FILE = EXPORT_DIR / 'export_status.json'  # 狀態檔案位置

# 匯出模式設定
EXPORT_MODE = 'monthly'  # 'monthly' = 按月份切分（每月一個 CSV），'batch' = 按筆數分批，'single' = 單一檔案
BATCH_SIZE = 10000  # 當 EXPORT_MODE = 'batch' 時，每個 CSV 檔案的資料筆數

# 月份匯出設定（當 EXPORT_MODE = 'monthly' 時使用）
YEAR = 2025  # 要匯出的年份
START_MONTH = 1  # 開始月份（1-12）
END_MONTH = 3  # 結束月份（1-12）- 暫時設為 3 以重新匯出 1-3 月

# VPN 檢查設定
CHECK_VPN = False  # 是否檢查 VPN（設為 False 可跳過檢查）
VPN_CHECK_METHODS = ['interface', 'route', 'process']  # VPN 檢查方法
VPN_WAIT_TIME = 60  # 如果 VPN 未連線，等待時間（秒），0 表示不等待直接退出
VPN_CHECK_HOST = None  # 可選：指定資料庫主機名稱用於檢查 VPN


# ============================================
# VPN 檢查功能
# ============================================

def check_vpn_by_interface():
    """透過檢查網路介面判斷 VPN 是否連線"""
    try:
        result = subprocess.run(
            ['ifconfig'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return False, "無法執行 ifconfig"
        
        output = result.stdout
        vpn_interfaces = ['utun', 'ppp', 'ipsec', 'tun', 'tap']
        found_interfaces = []
        
        for line in output.split('\n'):
            for vpn_if in vpn_interfaces:
                if line.startswith(vpn_if):
                    interface_name = line.split(':')[0]
                    if interface_name not in found_interfaces:
                        found_interfaces.append(interface_name)
        
        if found_interfaces:
            return True, f"VPN 已連線（介面: {', '.join(found_interfaces)}）"
        else:
            return False, "未偵測到 VPN 介面"
            
    except Exception as e:
        return False, f"檢查 VPN 時發生錯誤: {str(e)}"


def check_vpn_by_route():
    """透過檢查路由表判斷 VPN 是否連線"""
    try:
        result = subprocess.run(
            ['netstat', '-rn'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return False, "無法執行 netstat"
        
        output = result.stdout
        lines = output.split('\n')
        vpn_routes = []
        
        for line in lines:
            if re.search(r'\d+\.\d+\.\d+\.\d+', line):
                parts = line.split()
                if len(parts) >= 4:
                    destination = parts[0]
                    gateway = parts[1]
                    if gateway not in ['127.0.0.1', 'localhost', '*'] and '.' in gateway:
                        if destination not in ['default', '127.0.0.1', 'localhost']:
                            vpn_routes.append(f"{destination} -> {gateway}")
        
        if vpn_routes:
            return True, f"VPN 路由存在: {vpn_routes[0]}"
        else:
            return False, "未偵測到 VPN 路由"
            
    except Exception as e:
        return False, f"檢查路由時發生錯誤: {str(e)}"


def check_vpn_by_process():
    """透過檢查 VPN 相關進程判斷"""
    try:
        vpn_processes = [
            'openvpn', 'vpn', 'cisco', 'forticlient', 'nordvpn',
            'expressvpn', 'surfshark', 'wireguard',
        ]
        
        result = subprocess.run(
            ['ps', 'aux'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return False, "無法檢查進程"
        
        output = result.stdout.lower()
        found_processes = []
        
        for vpn_proc in vpn_processes:
            if vpn_proc in output:
                found_processes.append(vpn_proc)
        
        if found_processes:
            return True, f"偵測到 VPN 進程: {', '.join(found_processes)}"
        else:
            return False, "未偵測到 VPN 進程"
            
    except Exception as e:
        return False, f"檢查進程時發生錯誤: {str(e)}"


def check_vpn_by_host(host):
    """透過嘗試解析主機名稱判斷 VPN 是否可用"""
    try:
        import socket
        ip = socket.gethostbyname(host)
        return True, f"可以解析主機 {host} -> {ip}"
    except socket.gaierror:
        return False, f"無法解析主機 {host}，可能 VPN 未連線"
    except Exception as e:
        return False, f"檢查主機時發生錯誤: {str(e)}"


def check_vpn_connection(methods=None, custom_host=None):
    """
    檢查 VPN 連線狀態
    
    Returns:
        (is_connected, message): (是否連線, 訊息)
    """
    if methods is None:
        methods = VPN_CHECK_METHODS
    
    results = []
    
    if 'interface' in methods:
        connected, msg = check_vpn_by_interface()
        results.append(('介面檢查', connected, msg))
        if connected:
            return True, msg
    
    if 'route' in methods:
        connected, msg = check_vpn_by_route()
        results.append(('路由檢查', connected, msg))
        if connected:
            return True, msg
    
    if 'process' in methods:
        connected, msg = check_vpn_by_process()
        results.append(('進程檢查', connected, msg))
        if connected:
            return True, msg
    
    if 'host' in methods and custom_host:
        connected, msg = check_vpn_by_host(custom_host)
        results.append(('主機檢查', connected, msg))
        if connected:
            return True, msg
    
    details = '; '.join([f"{name}: {msg}" for name, connected, msg in results])
    return False, f"VPN 未連線。檢查結果: {details}"


# ============================================
# 主要功能
# ============================================

def connect_database(config, db_type=None):
    """連線到資料庫（支援 MySQL 和 PostgreSQL）"""
    if db_type is None:
        db_type = DB_TYPE_CONFIG
    
    try:
        if db_type == 'mysql':
            if not MYSQL_AVAILABLE:
                print("❌ 未安裝 pymysql，請執行: pip3 install pymysql")
                sys.exit(1)
            # MySQL 連線
            conn = pymysql.connect(
                host=config['host'],
                port=config['port'],
                user=config['user'],
                password=config['password'],
                database=config['database'],
                charset='utf8mb4',
                cursorclass=DictCursor
            )
        else:
            if not POSTGRESQL_AVAILABLE:
                print("❌ 未安裝 psycopg2，請執行: pip3 install psycopg2-binary")
                sys.exit(1)
            # PostgreSQL 連線
            conn = psycopg2.connect(**config)
        
        print(f"✅ 成功連線到 {db_type.upper()} 資料庫: {config['database']}")
        return conn
    except Exception as e:
        print(f"❌ 資料庫連線失敗: {e}")
        sys.exit(1)


def execute_query(conn, query, params=None, db_type=None):
    """執行 SQL 查詢（一次性載入所有資料）"""
    if db_type is None:
        db_type = DB_TYPE_CONFIG
    
    try:
        if db_type == 'mysql':
            # MySQL 使用 DictCursor 以返回字典格式
            cursor = conn.cursor(DictCursor)
        else:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        cursor.close()
        print(f"✅ 查詢成功，取得 {len(results)} 筆資料")
        return results
    except Exception as e:
        print(f"❌ 查詢執行失敗: {e}")
        if db_type != 'mysql':
            conn.rollback()
        raise


def execute_query_with_cursor(conn, query, params=None, db_type=None):
    """執行 SQL 查詢並返回游標（用於分批讀取，節省記憶體）"""
    if db_type is None:
        db_type = DB_TYPE_CONFIG
    
    try:
        if db_type == 'mysql':
            # MySQL 使用 DictCursor 以返回字典格式
            cursor = conn.cursor(DictCursor)
        else:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute(query, params)
        return cursor
    except Exception as e:
        print(f"❌ 查詢執行失敗: {e}")
        if db_type != 'mysql':
            conn.rollback()
        raise


def export_to_csv(data, filename):
    """匯出資料為 CSV（單一檔案）"""
    if not data:
        print("⚠️  沒有資料可匯出")
        return None
    
    filepath = EXPORT_DIR / filename
    
    try:
        # 取得欄位名稱
        fieldnames = list(data[0].keys())
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in data:
                # 處理 None 值
                clean_row = {k: (v if v is not None else '') for k, v in row.items()}
                writer.writerow(clean_row)
        
        print(f"✅ CSV 匯出成功: {filepath}")
        print(f"   檔案大小: {filepath.stat().st_size / 1024:.2f} KB")
        return filepath
    except Exception as e:
        print(f"❌ CSV 匯出失敗: {e}")
        return None


def export_to_csv_batch(cursor, base_filename, batch_size=BATCH_SIZE):
    """
    分批匯出資料為多個 CSV 檔案（解決記憶體不足問題）
    
    Args:
        cursor: 資料庫游標
        base_filename: 基礎檔名（不含副檔名）
        batch_size: 每個檔案的資料筆數
    
    Returns:
        list: 匯出的檔案路徑列表
    """
    exported_files = []
    
    try:
        # 取得第一筆資料以確定欄位名稱
        first_row = cursor.fetchone()
        if not first_row:
            log_message("⚠️  沒有資料可匯出")
            cursor.close()
            return []
        
        fieldnames = list(first_row.keys())
        file_index = 1
        row_count = 0
        current_file = None
        writer = None
        
        # 處理第一筆資料
        filepath = EXPORT_DIR / f"{base_filename}_part{file_index:03d}.csv"
        current_file = open(filepath, 'w', newline='', encoding='utf-8-sig')
        writer = csv.DictWriter(current_file, fieldnames=fieldnames)
        writer.writeheader()
        
        # 寫入第一筆
        clean_row = {k: (v if v is not None else '') for k, v in first_row.items()}
        writer.writerow(clean_row)
        row_count = 1
        
        # 分批讀取並寫入
        while True:
            rows = cursor.fetchmany(batch_size - row_count)
            if not rows:
                break
            
            for row in rows:
                clean_row = {k: (v if v is not None else '') for k, v in row.items()}
                writer.writerow(clean_row)
                row_count += 1
                
                # 如果達到批次大小，關閉當前檔案並開啟新檔案
                if row_count >= batch_size:
                    current_file.close()
                    file_size = filepath.stat().st_size / 1024 / 1024  # MB
                    log_message(f"✅ 已匯出: {filepath.name} ({row_count} 筆，{file_size:.2f} MB)")
                    exported_files.append(filepath)
                    
                    # 開啟新檔案
                    file_index += 1
                    filepath = EXPORT_DIR / f"{base_filename}_part{file_index:03d}.csv"
                    current_file = open(filepath, 'w', newline='', encoding='utf-8-sig')
                    writer = csv.DictWriter(current_file, fieldnames=fieldnames)
                    writer.writeheader()
                    row_count = 0
        
        # 關閉最後一個檔案
        if current_file and row_count > 0:
            current_file.close()
            file_size = filepath.stat().st_size / 1024 / 1024  # MB
            log_message(f"✅ 已匯出: {filepath.name} ({row_count} 筆，{file_size:.2f} MB)")
            exported_files.append(filepath)
        
        cursor.close()
        
        log_message(f"✅ 分批匯出完成，共 {len(exported_files)} 個檔案")
        total_size = sum(f.stat().st_size for f in exported_files) / 1024 / 1024  # MB
        log_message(f"   總大小: {total_size:.2f} MB")
        
        return exported_files
        
    except Exception as e:
        log_message(f"❌ 分批匯出失敗: {e}", 'ERROR')
        if current_file:
            current_file.close()
        if cursor:
            cursor.close()
        return exported_files


def log_message(message, level='INFO'):
    """記錄日誌訊息（同時輸出到終端和檔案）"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] [{level}] {message}"
    print(log_entry)
    
    # 同時寫入日誌檔案
    log_file = EXPORT_DIR / 'db_export.log'
    try:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + '\n')
    except:
        pass  # 如果無法寫入日誌，不影響主程式


# ============================================
# 狀態監控功能
# ============================================

def load_status():
    """載入匯出狀態"""
    if STATUS_FILE.exists():
        try:
            with open(STATUS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_status(status):
    """儲存匯出狀態"""
    try:
        with open(STATUS_FILE, 'w', encoding='utf-8') as f:
            json.dump(status, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log_message(f"⚠️  無法儲存狀態: {e}", 'WARNING')


def update_month_status(year, month, status_data):
    """更新指定月份的狀態"""
    status = load_status()
    key = f"{year}-{month:02d}"
    if key not in status:
        status[key] = {}
    
    status[key].update({
        **status_data,
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    save_status(status)


def get_month_status(year, month):
    """取得指定月份的狀態"""
    status = load_status()
    key = f"{year}-{month:02d}"
    return status.get(key, {})


def get_all_status():
    """取得所有月份的狀態"""
    return load_status()


def print_status_summary():
    """顯示狀態摘要"""
    status = get_all_status()
    if not status:
        print("📊 目前沒有任何匯出記錄")
        return
    
    print("\n" + "=" * 60)
    print("📊 匯出狀態摘要")
    print("=" * 60)
    
    total_files = 0
    total_rows = 0
    total_size = 0
    completed = 0
    in_progress = 0
    failed = 0
    
    for key in sorted(status.keys()):
        month_status = status[key]
        state = month_status.get('status', 'unknown')
        rows = month_status.get('rows', 0)
        file_size = month_status.get('file_size_mb', 0)
        filename = month_status.get('filename', 'N/A')
        
        total_files += 1
        total_rows += rows
        total_size += file_size
        
        if state == 'completed':
            completed += 1
            icon = "✅"
        elif state == 'in_progress':
            in_progress += 1
            icon = "⏳"
        elif state == 'failed':
            failed += 1
            icon = "❌"
        else:
            icon = "❓"
        
        print(f"{icon} {key}: {state.upper()} | {rows:,} 筆 | {file_size:.2f} MB | {filename}")
    
    print("-" * 60)
    print(f"總計: {total_files} 個月 | 完成: {completed} | 進行中: {in_progress} | 失敗: {failed}")
    print(f"總筆數: {total_rows:,} 筆 | 總大小: {total_size:.2f} MB")
    print("=" * 60 + "\n")


# ============================================
# 按月份匯出功能
# ============================================

def get_month_date_range(year, month):
    """取得指定月份的日期範圍"""
    from calendar import monthrange
    start_date = f"{year}-{month:02d}-01 00:00:00"
    last_day = monthrange(year, month)[1]
    end_date = f"{year}-{month:02d}-{last_day:02d} 23:59:59"
    return start_date, end_date


def export_monthly_data(conn, year, month, db_type):
    """匯出指定月份的資料"""
    start_date, end_date = get_month_date_range(year, month)
    month_key = f"{year}-{month:02d}"
    
    log_message(f"📅 開始匯出 {month_key} 的資料...")
    log_message(f"   時間範圍: {start_date} ~ {end_date}")
    
    # 更新狀態為進行中
    update_month_status(year, month, {
        'status': 'in_progress',
        'start_date': start_date,
        'end_date': end_date,
        'started_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    
    try:
        # 建立 SQL 查詢
        sql_query = SQL_QUERY_TEMPLATE.format(
            start_date=start_date,
            end_date=end_date
        )
        
        # 使用游標分批讀取
        cursor = execute_query_with_cursor(conn, sql_query, db_type=db_type)
        
        # 產生檔名
        filename = f"export_{month_key}.csv"
        base_filename = f"export_{month_key}"
        
        # 分批匯出
        exported_files = export_to_csv_batch(cursor, base_filename, BATCH_SIZE)
        
        if exported_files:
            # 計算總筆數和總大小
            total_rows = 0
            total_size = 0
            for filepath in exported_files:
                # 讀取檔案計算行數（減去標題列）
                try:
                    with open(filepath, 'r', encoding='utf-8-sig') as f:
                        file_rows = sum(1 for _ in f) - 1  # 減去標題列
                        total_rows += file_rows
                    total_size += filepath.stat().st_size / 1024 / 1024  # MB
                except:
                    pass
            
            # 更新狀態為完成
            update_month_status(year, month, {
                'status': 'completed',
                'rows': total_rows,
                'file_size_mb': total_size,
                'filename': filename if len(exported_files) == 1 else f"{base_filename}_part*.csv",
                'files_count': len(exported_files),
                'completed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            log_message(f"✅ {month_key} 匯出完成: {total_rows:,} 筆，{total_size:.2f} MB，{len(exported_files)} 個檔案")
            return True
        else:
            # 更新狀態為失敗
            update_month_status(year, month, {
                'status': 'failed',
                'error': '沒有資料可匯出',
                'failed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            log_message(f"⚠️  {month_key} 沒有資料可匯出")
            return False
            
    except Exception as e:
        # 更新狀態為失敗
        update_month_status(year, month, {
            'status': 'failed',
            'error': str(e),
            'failed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        log_message(f"❌ {month_key} 匯出失敗: {e}", 'ERROR')
        return False


def main():
    """主程式"""
    # 檢查是否為查詢狀態模式
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        print_status_summary()
        return 0
    
    log_message("=" * 50)
    log_message("資料庫自動匯出工具（支援 MySQL 和 PostgreSQL）")
    log_message("=" * 50)
    
    # 選擇使用環境變數或直接設定
    use_env = os.getenv('USE_ENV_CONFIG', 'false').lower() == 'true'
    config = DB_CONFIG_FROM_ENV if use_env else DB_CONFIG
    
    # 檢查必要設定
    if not config.get('database') or not config.get('user'):
        log_message("❌ 請先設定資料庫連線資訊！", 'ERROR')
        log_message("\n方式 1: 修改腳本中的 DB_CONFIG", 'INFO')
        log_message("方式 2: 設定環境變數並執行: USE_ENV_CONFIG=true python db_export_automation.py", 'INFO')
        sys.exit(1)
    
    # 檢查 VPN 連線（如果啟用）
    if CHECK_VPN:
        log_message("🔍 檢查 VPN 連線狀態...")
        vpn_host = VPN_CHECK_HOST or config.get('host')
        vpn_connected, vpn_message = check_vpn_connection(
            methods=VPN_CHECK_METHODS,
            custom_host=vpn_host if 'host' in VPN_CHECK_METHODS else None
        )
        
        if not vpn_connected:
            log_message(f"⚠️  {vpn_message}", 'WARNING')
            
            if VPN_WAIT_TIME > 0:
                log_message(f"⏳ 等待 {VPN_WAIT_TIME} 秒後重新檢查...", 'INFO')
                time.sleep(VPN_WAIT_TIME)
                
                # 重新檢查
                vpn_connected, vpn_message = check_vpn_connection(
                    methods=VPN_CHECK_METHODS,
                    custom_host=vpn_host if 'host' in VPN_CHECK_METHODS else None
                )
            
            if not vpn_connected:
                log_message("❌ VPN 未連線，無法繼續執行", 'ERROR')
                log_message("💡 請先連線 VPN 後再執行此腳本", 'INFO')
                sys.exit(1)
        else:
            log_message(f"✅ {vpn_message}", 'INFO')
    
    conn = None
    try:
        # 取得資料庫類型
        db_type = os.getenv('DB_TYPE', DB_TYPE_CONFIG).lower()
        log_message(f"🔌 正在連線 {db_type.upper()} 資料庫...")
        conn = connect_database(config, db_type)
        
        # 根據匯出模式選擇處理方式
        if EXPORT_MODE == 'monthly':
            log_message(f"📅 啟用按月份匯出模式（{YEAR}年 {START_MONTH}月 ~ {END_MONTH}月）")
            log_message("💡 每個月會匯出為獨立的 CSV 檔案")
            
            success_count = 0
            fail_count = 0
            
            for month in range(START_MONTH, END_MONTH + 1):
                if export_monthly_data(conn, YEAR, month, db_type):
                    success_count += 1
                else:
                    fail_count += 1
            
            log_message("=" * 50)
            log_message(f"✅ 月份匯出完成: 成功 {success_count} 個月，失敗 {fail_count} 個月")
            print_status_summary()
            return 0 if fail_count == 0 else 1
            
        elif EXPORT_MODE == 'batch':
            log_message(f"📦 啟用分批匯出模式（每 {BATCH_SIZE} 筆為一個檔案）")
            log_message("💡 此模式可避免記憶體不足問題")
            
            # 產生檔名（包含時間戳記）
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            base_filename = f"export_{timestamp}"
            
            # 使用游標分批讀取
            sql_query = SQL_QUERY_TEMPLATE.format(
                start_date=f"{YEAR}-01-01 00:00:00",
                end_date=f"{YEAR}-12-31 23:59:59"
            )
            cursor = execute_query_with_cursor(conn, sql_query, db_type=db_type)
            exported_files = export_to_csv_batch(cursor, base_filename, BATCH_SIZE)
            
            if exported_files:
                log_message(f"📁 匯出檔案列表:")
                for i, filepath in enumerate(exported_files, 1):
                    log_message(f"   {i}. {filepath}")
                log_message("=" * 50)
                log_message("✅ 執行成功完成")
                return 0
            else:
                log_message("❌ 匯出失敗", 'ERROR')
                return 1
        else:
            # 單一檔案模式
            log_message("📄 使用單一檔案匯出模式")
            log_message("⚠️  注意：大量資料可能導致記憶體不足")
            
            # 產生檔名（包含時間戳記）
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            base_filename = f"export_{timestamp}"
            
            # 一次性載入所有資料
            sql_query = SQL_QUERY_TEMPLATE.format(
                start_date=f"{YEAR}-01-01 00:00:00",
                end_date=f"{YEAR}-12-31 23:59:59"
            )
            results = execute_query(conn, sql_query, db_type=db_type)
            filename = f"{base_filename}.csv"
            filepath = export_to_csv(results, filename)
            
            if filepath:
                log_message(f"📁 檔案位置: {filepath}")
                log_message("=" * 50)
                log_message("✅ 執行成功完成")
                return 0
            else:
                log_message("❌ 匯出失敗", 'ERROR')
                return 1
        
    except Exception as e:
        log_message(f"❌ 執行過程中發生錯誤: {str(e)}", 'ERROR')
        import traceback
        log_message(traceback.format_exc(), 'ERROR')
        return 1
        
    finally:
        if conn:
            conn.close()
            log_message("✅ 資料庫連線已關閉")


if __name__ == '__main__':
    main()
