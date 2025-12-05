"""
檢查所有資料集的欄位名稱一致性
"""
import json
import os
from pathlib import Path
from collections import defaultdict

def get_columns_from_json(file_path):
    """從 JSON 檔案中提取欄位名稱"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data and len(data['data']) > 0:
                return set(data['data'][0].keys())
    except Exception as e:
        print(f"讀取檔案 {file_path} 時發生錯誤: {e}")
    return set()

def check_dataset_consistency(base_path, dataset_name):
    """檢查特定資料集的欄位一致性"""
    dataset_path = Path(base_path) / dataset_name
    
    print(f"\n{'='*80}")
    print(f"資料集: {dataset_name}")
    print(f"{'='*80}\n")
    
    # 收集所有檔案的欄位
    file_columns = {}
    
    for json_file in sorted(dataset_path.glob("*.json")):
        columns = get_columns_from_json(json_file)
        file_columns[json_file.name] = columns
        print(f"{json_file.name}: {len(columns)} 個欄位")
    
    # 分析欄位一致性
    print(f"\n{'-'*80}")
    print("欄位詳細分析:")
    print(f"{'-'*80}\n")
    
    # 收集所有獨特欄位
    all_columns = set()
    for cols in file_columns.values():
        all_columns.update(cols)
    
    # 檢查每個欄位在哪些檔案中出現
    column_presence = defaultdict(list)
    for col in sorted(all_columns):
        for filename, cols in file_columns.items():
            if col in cols:
                column_presence[col].append(filename)
    
    # 分類欄位
    common_columns = []
    partial_columns = []
    
    total_files = len(file_columns)
    for col, files in column_presence.items():
        if len(files) == total_files:
            common_columns.append(col)
        else:
            partial_columns.append((col, files))
    
    print(f"✓ 所有檔案都有的共同欄位 ({len(common_columns)} 個):")
    for col in sorted(common_columns):
        print(f"  - {col}")
    
    if partial_columns:
        print(f"\n✗ 僅部分檔案有的欄位 ({len(partial_columns)} 個):")
        for col, files in sorted(partial_columns, key=lambda x: (len(x[1]), x[0])):
            print(f"\n  欄位: {col}")
            print(f"  出現在 {len(files)}/{total_files} 個檔案:")
            for f in files:
                print(f"    - {f}")
    
    # 比較 before 和 after 版本
    print(f"\n{'-'*80}")
    print("Before vs After 版本欄位比較:")
    print(f"{'-'*80}\n")
    
    years = set()
    for filename in file_columns.keys():
        year = filename.split('_')[0]
        years.add(year)
    
    for year in sorted(years):
        before_file = f"{year}_before.json"
        after_file = f"{year}_after.json"
        
        if before_file in file_columns and after_file in file_columns:
            before_cols = file_columns[before_file]
            after_cols = file_columns[after_file]
            
            only_before = before_cols - after_cols
            only_after = after_cols - before_cols
            common = before_cols & after_cols
            
            print(f"\n{year} 年度:")
            print(f"  共同欄位: {len(common)} 個")
            
            if only_before:
                print(f"  僅在 before 版本: {len(only_before)} 個")
                for col in sorted(only_before):
                    print(f"    - {col}")
            
            if only_after:
                print(f"  僅在 after 版本: {len(only_after)} 個")
                for col in sorted(only_after):
                    print(f"    - {col}")
            
            if not only_before and not only_after:
                print(f"  ✓ 兩個版本的欄位完全一致")
    
    return file_columns, common_columns, partial_columns

def main():
    base_path = Path(r"c:\Users\USCC\Desktop\論文\dataset")
    
    datasets = [
        "臺南市道路交通事故原因傷亡統計",
        "臺南市道路交通事故當事者區分統計"
    ]
    
    all_results = {}
    
    for dataset in datasets:
        results = check_dataset_consistency(base_path, dataset)
        all_results[dataset] = results
    
    # 總結報告
    print(f"\n\n{'='*80}")
    print("總結報告")
    print(f"{'='*80}\n")
    
    for dataset, (file_columns, common_columns, partial_columns) in all_results.items():
        print(f"\n{dataset}:")
        print(f"  檔案數量: {len(file_columns)}")
        print(f"  共同欄位數量: {len(common_columns)}")
        print(f"  不一致欄位數量: {len(partial_columns)}")
        
        if partial_columns:
            print(f"  ⚠ 警告: 發現欄位不一致!")
        else:
            print(f"  ✓ 所有檔案的欄位完全一致")

if __name__ == "__main__":
    main()
