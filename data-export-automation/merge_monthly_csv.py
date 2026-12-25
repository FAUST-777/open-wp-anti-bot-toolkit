#!/usr/bin/env python3
"""
合併每個月的分批 CSV 檔案為單一檔案
並刪除舊的分批檔案
"""

import csv
from pathlib import Path
from datetime import datetime
import glob

# 設定
EXPORT_DIR = Path('~/Downloads/2025_MKT_AD_data')
YEAR = 2025
START_MONTH = 1
END_MONTH = 2  # 只處理 1-2 月

def merge_monthly_csv(year, month):
    """合併指定月份的所有 part CSV 檔案"""
    month_key = f"{year}-{month:02d}"
    base_filename = f"export_{month_key}"
    
    # 找出所有該月份的 part 檔案
    pattern = str(EXPORT_DIR / f"{base_filename}_part*.csv")
    part_files = sorted(glob.glob(pattern))
    
    if not part_files:
        print(f"⚠️  {month_key}: 找不到 part 檔案，可能已經合併或不存在")
        return False
    
    print(f"📅 處理 {month_key}: 找到 {len(part_files)} 個 part 檔案")
    
    # 最終檔案名稱
    final_filename = EXPORT_DIR / f"{base_filename}.csv"
    
    try:
        # 讀取第一個檔案取得欄位名稱
        with open(part_files[0], 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            fieldnames = next(reader)  # 讀取標題列
        
        # 寫入最終檔案
        total_rows = 0
        with open(final_filename, 'w', newline='', encoding='utf-8-sig') as outfile:
            writer = csv.writer(outfile)
            writer.writerow(fieldnames)  # 寫入標題列
            
            # 合併所有 part 檔案
            for part_file in part_files:
                with open(part_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.reader(f)
                    next(reader)  # 跳過標題列
                    
                    for row in reader:
                        writer.writerow(row)
                        total_rows += 1
        
        # 計算檔案大小
        file_size_mb = final_filename.stat().st_size / 1024 / 1024
        
        print(f"✅ {month_key}: 合併完成，{total_rows:,} 筆，{file_size_mb:.2f} MB")
        
        # 刪除舊的 part 檔案
        deleted_count = 0
        for part_file in part_files:
            try:
                Path(part_file).unlink()
                deleted_count += 1
            except Exception as e:
                print(f"⚠️  無法刪除 {part_file}: {e}")
        
        print(f"🗑️  {month_key}: 已刪除 {deleted_count} 個 part 檔案")
        return True
        
    except Exception as e:
        print(f"❌ {month_key}: 合併失敗: {e}")
        return False


def main():
    """主程式"""
    print("=" * 60)
    print("開始合併每個月的 CSV 檔案")
    print("=" * 60)
    print()
    
    if not EXPORT_DIR.exists():
        print(f"❌ 匯出目錄不存在: {EXPORT_DIR}")
        return 1
    
    success_count = 0
    fail_count = 0
    
    for month in range(START_MONTH, END_MONTH + 1):
        if merge_monthly_csv(YEAR, month):
            success_count += 1
        else:
            fail_count += 1
        print()
    
    print("=" * 60)
    print(f"✅ 合併完成: 成功 {success_count} 個月，失敗 {fail_count} 個月")
    print("=" * 60)
    
    # 列出最終檔案
    print("\n📁 最終檔案列表:")
    for month in range(START_MONTH, END_MONTH + 1):
        month_key = f"{YEAR}-{month:02d}"
        final_file = EXPORT_DIR / f"export_{month_key}.csv"
        if final_file.exists():
            file_size_mb = final_file.stat().st_size / 1024 / 1024
            # 計算行數
            with open(final_file, 'r', encoding='utf-8-sig') as f:
                row_count = sum(1 for _ in f) - 1  # 減去標題列
            print(f"  ✅ {final_file.name}: {row_count:,} 筆，{file_size_mb:.2f} MB")
        else:
            print(f"  ❌ {final_file.name}: 不存在")
    
    return 0 if fail_count == 0 else 1


if __name__ == '__main__':
    exit(main())
