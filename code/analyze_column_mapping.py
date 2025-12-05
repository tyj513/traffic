"""
深入分析資料集欄位並提供統一方案
"""
import json
from pathlib import Path
from collections import defaultdict

def get_all_columns_from_json(file_path):
    """從 JSON 檔案中提取所有欄位名稱"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data and len(data['data']) > 0:
                return list(data['data'][0].keys())
    except Exception as e:
        print(f"讀取檔案 {file_path} 時發生錯誤: {e}")
    return []

def analyze_dataset(base_path, dataset_name):
    """分析資料集並建議標準欄位名稱"""
    dataset_path = Path(base_path) / dataset_name
    
    print(f"\n{'='*100}")
    print(f"資料集: {dataset_name}")
    print(f"{'='*100}\n")
    
    # 收集所有檔案的欄位
    all_file_columns = {}
    for json_file in sorted(dataset_path.glob("*.json")):
        columns = get_all_columns_from_json(json_file)
        all_file_columns[json_file.name] = columns
        print(f"{json_file.name:20s} => {len(columns):2d} 欄位")
    
    # 建立欄位對應關係
    print(f"\n{'-'*100}")
    print("欄位對應分析 (找出語意相同但名稱不同的欄位):")
    print(f"{'-'*100}\n")
    
    # 收集所有獨特欄位及其出現的檔案
    column_files = defaultdict(list)
    for filename, columns in all_file_columns.items():
        for col in columns:
            column_files[col].append(filename)
    
    # 按照語意分組欄位
    print("逐欄位詳細列表:\n")
    
    for col in sorted(column_files.keys()):
        files = column_files[col]
        print(f"欄位名稱: {col}")
        print(f"  出現次數: {len(files)}/{len(all_file_columns)}")
        print(f"  出現檔案: {', '.join(files)}")
        print()
    
    return all_file_columns, column_files

def suggest_standard_columns(all_file_columns, column_files):
    """建議標準化的欄位名稱"""
    print(f"\n{'='*100}")
    print("建議的欄位統一方案:")
    print(f"{'='*100}\n")
    
    # 手動定義語意相同的欄位群組
    column_groups = []
    
    # 分析並建議標準名稱
    used_columns = set()
    
    for col, files in sorted(column_files.items(), key=lambda x: -len(x[1])):
        if col in used_columns:
            continue
        
        # 尋找相似的欄位
        similar_cols = [col]
        for other_col in column_files.keys():
            if other_col in used_columns or other_col == col:
                continue
            
            # 檢查是否語意相似
            if are_similar_columns(col, other_col):
                similar_cols.append(other_col)
                used_columns.add(other_col)
        
        if len(similar_cols) > 1:
            column_groups.append(similar_cols)
            used_columns.add(col)
    
    return column_groups

def are_similar_columns(col1, col2):
    """判斷兩個欄位是否語意相似"""
    # 移除特殊字符和數字前綴進行比較
    import re
    
    clean1 = re.sub(r'^[\d\-\.]+', '', col1)  # 移除開頭的數字
    clean1 = re.sub(r'[\[\]\(\)]', '', clean1)  # 移除括號
    clean1 = re.sub(r'名稱$', '', clean1)  # 移除結尾的"名稱"
    
    clean2 = re.sub(r'^[\d\-\.]+', '', col2)
    clean2 = re.sub(r'[\[\]\(\)]', '', clean2)
    clean2 = re.sub(r'名稱$', '', clean2)
    
    # 檢查核心關鍵字是否相同
    return clean1 == clean2 and clean1 != ''

def create_mapping_table(base_path, dataset_name):
    """建立完整的欄位映射表"""
    all_file_columns, column_files = analyze_dataset(base_path, dataset_name)
    
    # 手動定義映射關係
    print(f"\n{'='*100}")
    print("建議的標準化欄位映射表:")
    print(f"{'='*100}\n")
    
    # 根據資料集類型定義映射
    if "原因傷亡統計" in dataset_name:
        mappings = define_casualty_mappings(column_files)
    else:  # 當事者區分統計
        mappings = define_party_mappings(column_files)
    
    # 打印映射表
    print(f"{'標準欄位名稱':<30s} | {'替代名稱':<50s} | {'說明':<20s}")
    print("-" * 100)
    for standard, variants, desc in mappings:
        variants_str = ', '.join(variants) if variants else '(無變體)'
        print(f"{standard:<30s} | {variants_str:<50s} | {desc:<20s}")
    
    return mappings

def define_casualty_mappings(column_files):
    """定義原因傷亡統計的欄位映射"""
    mappings = [
        ("案件編號", ["總編號[案件編號]", "總編號(案件編號)"], "案件唯一識別碼"),
        ("序號", ["Seq"], "資料序號"),
        ("發生日期", [], "事故發生日期"),
        ("發生時間", [], "事故發生時間"),
        ("GPS經度", [], "經度座標"),
        ("GPS緯度", [], "緯度座標"),
        ("案件類別", ["案件類別名稱"], "案件類型"),
        ("地址類型", ["地址類型名稱"], "地址類型分類"),
        ("發生地點", ["發生縣市名稱", "2.發生縣市"], "事故發生地點"),
        ("24小時死亡人數", ["24小時內死亡人數", "3-1.24小時內死亡人數"], "24小時內死亡"),
        ("2-30日死亡人數", ["2-30日內死亡人數", "3-2.2-30日內死亡人數"], "2-30日內死亡"),
        ("受傷人數", [], "受傷人數"),
        ("天候", ["天候名稱"], "天候狀況"),
        ("道路照明", ["道路照明設備", "道路照明設備(11207新增)"], "道路照明情況"),
        ("速限", ["速限-第1當事者", "7.速限(第1當事者)"], "速限限制"),
        ("道路型態", ["道路型態大類別名稱"], "道路型態"),
        ("事故位置", ["事故位置大類別名稱"], "事故位置類型"),
        ("號誌種類", ["號誌-號誌種類名稱"], "號誌類型"),
        ("事故類型", ["事故類型及型態"], "事故類型與型態"),
        ("肇事原因", ["34.初步分析研判子類別-主要"], "主要肇事原因"),
    ]
    return mappings

def define_party_mappings(column_files):
    """定義當事者區分統計的欄位映射"""
    mappings = [
        ("案件編號", ["總編號[案件編號]", "總編號(案件編號)"], "案件唯一識別碼"),
        ("序號", ["Seq"], "資料序號"),
        ("當事者順位", [], "當事者順序"),
        ("案件類別", [], "案件類型"),
        ("國籍", [], "當事者國籍"),
        ("性別", ["當事者屬性別名稱", "當事者屬[性]別", "17.當事者屬(性)別"], "當事者性別"),
        ("性別代碼", ["當事者屬性別代碼"], "性別代碼"),
        ("年齡", ["當事者事故發生時年齡"], "當事者年齡"),
        ("車種大類", ["當事者區分類別大類別名稱-車種", "當事者區分[大類別]", "26.當事者區分(大類別)"], "車種大分類"),
        ("車種小類", ["當事者區分類別子類別名稱-車種", "當事者區分[類別]", "26.當事者區分(類別)"], "車種細分類"),
        ("牌照種類", ["牌照種類名稱"], "牌照類型"),
        ("受傷程度", ["受傷程度名稱", "受傷程度", "22.受傷程度"], "受傷程度"),
        ("主要傷處", ["主要傷處名稱", "主要傷處", "23.主要傷處"], "主要受傷部位"),
        ("保護裝備", ["保護裝備名稱", "保護裝備", "24.保護裝備"], "保護裝備使用"),
        ("肇因", ["肇因研判子類別名稱-個別", "初步分析研判子類別-個別", "34.初步分析研判子類別-個別"], "個別肇事因素"),
    ]
    return mappings

def main():
    base_path = Path(r"c:\Users\USCC\Desktop\論文\dataset")
    
    datasets = [
        "臺南市道路交通事故原因傷亡統計",
        "臺南市道路交通事故當事者區分統計"
    ]
    
    print("\n" + "="*100)
    print("臺南市交通事故資料集欄位統一分析報告")
    print("="*100)
    
    all_mappings = {}
    
    for dataset in datasets:
        mappings = create_mapping_table(base_path, dataset)
        all_mappings[dataset] = mappings
    
    # 總結建議
    print(f"\n\n{'='*100}")
    print("統一建議:")
    print(f"{'='*100}\n")
    
    print("1. 建議採用「最短且清晰」的欄位名稱作為標準")
    print("2. 移除欄位名稱中的數字編號前綴 (如 '3-1.', '7.', '17.' 等)")
    print("3. 移除欄位名稱中的括號說明 (如 '(11207新增)')")
    print("4. 統一使用「名稱」或不使用「名稱」後綴")
    print("5. 建立欄位映射字典,在資料讀取時自動轉換")
    print("\n建議執行步驟:")
    print("  a) 建立統一的欄位名稱標準")
    print("  b) 編寫資料標準化腳本")
    print("  c) 將所有 JSON 檔案轉換為標準格式")
    print("  d) 驗證轉換後的資料完整性")

if __name__ == "__main__":
    main()
