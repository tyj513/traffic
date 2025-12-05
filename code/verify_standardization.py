"""
驗證標準化後 CSV 檔案的欄位一致性
"""
import pandas as pd
from pathlib import Path
from collections import defaultdict

def check_column_consistency(dataset_path: Path):
    """檢查資料集中所有檔案的欄位一致性"""
    
    all_columns = defaultdict(list)
    
    for csv_file in sorted(dataset_path.glob("*.csv")):
        df = pd.read_csv(csv_file, encoding='utf-8-sig', nrows=0)
        columns = df.columns.tolist()
        
        for col in columns:
            all_columns[col].append(csv_file.name)
    
    return all_columns

def main():
    base_path = Path(r"c:\Users\USCC\Desktop\論文\dataset_csv_standardized")
    
    print("="*100)
    print("CSV 欄位一致性驗證報告")
    print("="*100)
    
    for dataset_name in ["臺南市道路交通事故原因傷亡統計", "臺南市道路交通事故當事者區分統計"]:
        dataset_path = base_path / dataset_name
        
        if not dataset_path.exists():
            print(f"\n⚠️  資料集不存在: {dataset_name}")
            continue
        
        print(f"\n資料集: {dataset_name}")
        print("-"*100)
        
        all_columns = check_column_consistency(dataset_path)
        
        total_files = len(list(dataset_path.glob("*.csv")))
        
        # 找出共同欄位和不一致欄位
        common_columns = [col for col, files in all_columns.items() if len(files) == total_files]
        inconsistent_columns = {col: files for col, files in all_columns.items() if len(files) < total_files}
        
        print(f"\n檔案總數: {total_files}")
        print(f"共同欄位數: {len(common_columns)}")
        print(f"不一致欄位數: {len(inconsistent_columns)}")
        
        if common_columns:
            print(f"\n✅ 共同欄位 (出現在所有 {total_files} 個檔案中):")
            for col in sorted(common_columns):
                print(f"   - {col}")
        
        if inconsistent_columns:
            print(f"\n⚠️  不一致欄位:")
            for col, files in sorted(inconsistent_columns.items()):
                print(f"   - {col} (出現在 {len(files)}/{total_files} 個檔案)")
                for f in files:
                    print(f"     * {f}")
        else:
            print(f"\n✅ 所有欄位都是一致的!")
        
        print("\n" + "="*100)
    
    print("\n驗證完成!")

if __name__ == "__main__":
    main()
