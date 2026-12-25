#!/usr/bin/env python3
"""
商品分類腳本
分析 CSV 中的商品名稱，套用 META 興趣商品分類
"""

import csv
from pathlib import Path
from collections import defaultdict
import re

# 設定
INPUT_DIR = Path('~/data/ad_export')
OUTPUT_DIR = INPUT_DIR  # 輸出到同一個目錄
YEAR = 2025
START_MONTH = 1
END_MONTH = 12

# META 興趣商品分類關鍵字（繁體中文）
CATEGORY_KEYWORDS = {
    'Clothing & Accessories': [
        # 服飾類
        '衣服', '服裝', '上衣', '下著', '褲子', '裙子', '洋裝', '連身', '套裝',
        '外套', '大衣', '風衣', '夾克', '背心', '針織', '毛衣', '刷毛', '保暖',
        'T恤', 'T-shirt', '襯衫', 'POLO', '短袖', '長袖', '無袖',
        '牛仔', '休閒', '運動', '瑜珈', '健身', '跑步', '慢跑',
        '內衣', '內褲', '睡衣', '家居服', '睡袍',
        '襪子', '絲襪', '褲襪', '圍巾', '手套', '帽子', '毛帽', '棒球帽',
        '包包', '背包', '手提包', '側背包', '斜背包', '後背包', '錢包', '皮夾',
        '鞋子', '球鞋', '運動鞋', '休閒鞋', '靴子', '涼鞋', '拖鞋',
        '飾品', '項鍊', '手鍊', '耳環', '戒指', '手錶', '眼鏡', '太陽眼鏡',
        '皮帶', '領帶', '領結',
        # 英文關鍵字
        'shirt', 'pants', 'dress', 'jacket', 'coat', 'sweater', 'hoodie',
        'shoes', 'sneakers', 'boots', 'bag', 'accessories', 'jewelry'
    ],
    'Beauty & Personal Care': [
        # 美妝保養
        '化妝', '彩妝', '口紅', '唇膏', '唇彩', '粉底', '遮瑕', '蜜粉', '粉餅',
        '眼影', '眼線', '睫毛膏', '眉筆', '腮紅', '修容', '打亮',
        '保養', '護膚', '面膜', '精華', '乳液', '化妝水', '卸妝', '洗面乳',
        '防曬', '隔離', 'BB霜', 'CC霜', '氣墊',
        '香水', '香氛', '身體乳', '護手霜', '護唇膏',
        '美甲', '指甲油', '美睫', '假睫毛',
        '洗髮', '潤髮', '護髮', '髮膜', '髮油', '造型',
        '電棒', '離子夾', '吹風機', '梳子', '髮夾',
        # 英文關鍵字
        'makeup', 'cosmetic', 'skincare', 'beauty', 'perfume', 'shampoo', 'hair'
    ],
    'Home & Garden': [
        # 居家用品
        '家具', '沙發', '桌子', '椅子', '床', '床墊', '床單', '被套', '枕頭',
        '窗簾', '地毯', '地墊', '抱枕', '靠墊',
        '收納', '置物', '櫃子', '抽屜', '衣櫃', '鞋櫃',
        '廚房', '餐具', '碗', '盤子', '杯子', '水壺', '保溫瓶',
        '家電', '電器', '清潔', '掃地', '拖地', '吸塵器',
        '燈具', '檯燈', '吊燈', '夜燈',
        '裝飾', '擺設', '相框', '花瓶', '香氛', '蠟燭',
        '園藝', '植物', '盆栽', '花盆', '種子',
        # 英文關鍵字
        'furniture', 'home', 'garden', 'kitchen', 'decor', 'appliance'
    ],
    'Electronics': [
        # 電子產品
        '手機', 'iPhone', 'Android', '平板', 'iPad', '電腦', '筆電', '筆記型',
        '耳機', '藍牙', '音響', '喇叭', '麥克風',
        '相機', '攝影', '錄影', '鏡頭',
        '充電', '充電器', '行動電源', '傳輸線', '線材',
        '螢幕', '顯示器', '鍵盤', '滑鼠', '手寫板',
        '遊戲', '遊戲機', 'Switch', 'PlayStation', 'Xbox',
        '智慧', '智能', '手環', '手錶', '智慧錶',
        # 英文關鍵字
        'phone', 'computer', 'laptop', 'tablet', 'headphone', 'camera', 'electronic'
    ],
    'Food & Beverage': [
        # 食品飲料
        '食品', '零食', '餅乾', '糖果', '巧克力', '蛋糕', '甜點', '點心',
        '飲料', '茶', '咖啡', '果汁', '牛奶', '優格',
        '泡麵', '即食', '調理包', '罐頭',
        '米', '麵', '油', '醬料', '調味',
        '保健食品', '維他命', '營養', '補充',
        # 英文關鍵字
        'food', 'snack', 'beverage', 'drink', 'coffee', 'tea'
    ],
    'Health & Fitness': [
        # 健康健身
        '健身', '運動', '瑜珈', '跑步', '慢跑', '重訓',
        '啞鈴', '彈力帶', '瑜珈墊', '運動服', '運動鞋',
        '體重計', '體脂計', '血壓計',
        '保健', '維他命', '營養', '補充品', '蛋白質',
        '按摩', '按摩器', '筋膜槍', '滾筒',
        # 英文關鍵字
        'fitness', 'health', 'gym', 'yoga', 'exercise', 'supplement'
    ],
    'Sports & Outdoors': [
        # 運動戶外
        '運動', '球類', '籃球', '足球', '網球', '羽球', '桌球',
        '登山', '露營', '戶外', '帳篷', '睡袋', '背包',
        '自行車', '腳踏車', '單車', '安全帽',
        '游泳', '泳衣', '泳鏡', '浮板',
        # 英文關鍵字
        'sports', 'outdoor', 'camping', 'hiking', 'bicycle', 'bike'
    ],
    'Toys & Games': [
        # 玩具遊戲
        '玩具', '玩偶', '娃娃', '模型', '積木', '拼圖',
        '遊戲', '桌遊', '卡牌', '電玩',
        '公仔', '扭蛋', '盲盒',
        # 英文關鍵字
        'toy', 'game', 'doll', 'puzzle', 'board game'
    ],
    'Books & Media': [
        # 書籍媒體
        '書', '書籍', '雜誌', '漫畫', '小說',
        'CD', 'DVD', '藍光', '音樂', '影片',
        # 英文關鍵字
        'book', 'magazine', 'comic', 'music', 'movie'
    ],
    'Automotive': [
        # 汽車用品
        '汽車', '機車', '機車用品', '車用', '車內',
        '安全座椅', '行車記錄器', '導航', '車充',
        # 英文關鍵字
        'car', 'auto', 'automotive', 'vehicle'
    ],
    'Pet Supplies': [
        # 寵物用品
        '寵物', '狗', '貓', '飼料', '罐頭', '玩具', '用品',
        '牽繩', '項圈', '貓砂', '貓抓板',
        # 英文關鍵字
        'pet', 'dog', 'cat', 'pet supply'
    ],
    'Baby & Kids': [
        # 嬰幼兒用品
        '嬰兒', '寶寶', '幼兒', '兒童', '小孩',
        '尿布', '奶粉', '奶瓶', '嬰兒車', '安全座椅',
        '童裝', '童鞋', '玩具',
        # 英文關鍵字
        'baby', 'kids', 'child', 'infant', 'diaper'
    ],
    'Other': []  # 其他未分類
}

def classify_product(name):
    """
    根據商品名稱分類
    返回 META 興趣商品分類
    """
    if not name or not isinstance(name, str):
        return 'Other'
    
    name_lower = name.lower()
    name_original = name
    
    # 計算每個分類的匹配分數
    category_scores = defaultdict(int)
    
    for category, keywords in CATEGORY_KEYWORDS.items():
        if category == 'Other':
            continue
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            # 完全匹配
            if keyword_lower in name_lower:
                category_scores[category] += 2
            # 部分匹配（至少 3 個字元）
            elif len(keyword_lower) >= 3 and keyword_lower in name_lower:
                category_scores[category] += 1
    
    # 如果沒有匹配，返回 Other
    if not category_scores:
        return 'Other'
    
    # 返回分數最高的分類
    return max(category_scores.items(), key=lambda x: x[1])[0]


def process_csv_file(input_file, output_file):
    """
    處理單一 CSV 檔案
    讀取商品名稱，分類，並寫入新檔案
    """
    categories_count = defaultdict(int)
    total_rows = 0
    
    try:
        with open(input_file, 'r', encoding='utf-8-sig') as infile:
            reader = csv.DictReader(infile)
            fieldnames = reader.fieldnames
            
            # 檢查是否有 name 欄位
            if 'name' not in fieldnames:
                print(f"⚠️  {input_file.name}: 找不到 'name' 欄位")
                return None, {}
            
            # 準備輸出
            output_rows = []
            
            for row in reader:
                total_rows += 1
                name = row.get('name', '')
                category = classify_product(name)
                
                # 加入分類欄位
                row['category'] = category
                output_rows.append(row)
                categories_count[category] += 1
        
        # 寫入新檔案
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames + ['category'])
            writer.writeheader()
            writer.writerows(output_rows)
        
        print(f"✅ {input_file.name}: 處理完成，{total_rows:,} 筆")
        return total_rows, categories_count
        
    except Exception as e:
        print(f"❌ {input_file.name}: 處理失敗: {e}")
        return None, {}


def main():
    """主程式"""
    print("=" * 60)
    print("商品分類處理")
    print("=" * 60)
    print()
    
    if not INPUT_DIR.exists():
        print(f"❌ 輸入目錄不存在: {INPUT_DIR}")
        return 1
    
    # 統計資料
    all_categories_count = defaultdict(int)  # 總計各類別數量
    monthly_categories = defaultdict(lambda: defaultdict(int))  # 每個月的各類別數量
    
    # 處理每個月的檔案
    for month in range(START_MONTH, END_MONTH + 1):
        month_key = f"{YEAR}-{month:02d}"
        input_file = INPUT_DIR / f"export_{month_key}.csv"
        
        if not input_file.exists():
            print(f"⚠️  {input_file.name}: 檔案不存在，跳過")
            continue
        
        # 輸出檔名加上 ML_OK
        output_file = INPUT_DIR / f"export_{month_key}_ML_OK.csv"
        
        total_rows, categories_count = process_csv_file(input_file, output_file)
        
        if total_rows is not None:
            # 累計總計
            for category, count in categories_count.items():
                all_categories_count[category] += count
                monthly_categories[month_key][category] += count
    
    print()
    print("=" * 60)
    print("📊 統計結果")
    print("=" * 60)
    
    # 總計各類別數量
    print("\n【總計各類別數量】")
    print("-" * 60)
    for category in sorted(all_categories_count.keys()):
        count = all_categories_count[category]
        percentage = (count / sum(all_categories_count.values()) * 100) if sum(all_categories_count.values()) > 0 else 0
        print(f"  {category:30s}: {count:>12,} 筆 ({percentage:5.2f}%)")
    
    # 每個月的各類別數量
    print("\n【每個月的各類別數量】")
    print("-" * 60)
    for month_key in sorted(monthly_categories.keys()):
        print(f"\n  {month_key}:")
        month_total = sum(monthly_categories[month_key].values())
        for category in sorted(monthly_categories[month_key].keys()):
            count = monthly_categories[month_key][category]
            percentage = (count / month_total * 100) if month_total > 0 else 0
            print(f"    {category:30s}: {count:>10,} 筆 ({percentage:5.2f}%)")
    
    print()
    print("=" * 60)
    print("✅ 處理完成")
    print("=" * 60)
    print(f"\n📁 輸出檔案位置: {OUTPUT_DIR}")
    print("   檔名格式: export_YYYY-MM_ML_OK.csv")
    
    return 0


if __name__ == '__main__':
    exit(main())
