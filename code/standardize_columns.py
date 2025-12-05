"""
資料集欄位標準化腳本
將所有 JSON 檔案的欄位名稱統一為標準格式
"""
import json
from pathlib import Path
from typing import Dict, List

# ===== 原因傷亡統計 欄位映射表 =====
CASUALTY_COLUMN_MAPPING = {
    # 標準名稱: [可能的變體名稱]
    "案件編號": ["案件編號", "總編號[案件編號]", "總編號(案件編號)"],
    "序號": ["Seq"],
    "發生日期": ["發生日期"],
    "發生時間": ["發生時間"],
    "GPS經度": ["GPS經度"],
    "GPS緯度": ["GPS緯度"],
    "案件類別": ["案件類別", "案件類別名稱"],
    "地址類型": ["地址類型", "地址類型名稱"],
    "發生地點": ["發生縣市名稱", "2.發生縣市"],
    "24小時死亡人數": ["24小時內死亡人數", "3-1.24小時內死亡人數"],
    "2-30日死亡人數": ["2-30日內死亡人數", "3-2.2-30日內死亡人數"],
    "受傷人數": ["受傷人數"],
    "天候": ["天候名稱"],
    "道路照明": ["道路照明設備", "道路照明設備(11207新增)"],
    "速限": ["速限-第1當事者", "7.速限(第1當事者)"],
    "道路型態": ["道路型態大類別名稱"],
    "事故位置": ["事故位置大類別名稱"],
    "號誌種類": ["號誌-號誌種類名稱"],
    "事故類型": ["事故類型及型態"],
    "肇事原因": ["34.初步分析研判子類別-主要"],
}

# ===== 當事者區分統計 欄位映射表 =====
PARTY_COLUMN_MAPPING = {
    # 標準名稱: [可能的變體名稱]
    "案件編號": ["案件編號", "總編號[案件編號]", "總編號(案件編號)"],
    "序號": ["Seq"],
    "當事者順位": ["當事者順位"],
    "案件類別": ["案件類別"],
    "國籍": ["國籍"],
    "性別": ["當事者屬性別名稱", "當事者屬[性]別", "17.當事者屬(性)別"],
    "性別代碼": ["當事者屬性別代碼"],
    "年齡": ["當事者事故發生時年齡"],
    "車種大類": ["當事者區分類別大類別名稱-車種", "當事者區分[大類別]", "26.當事者區分(大類別)"],
    "車種小類": ["當事者區分類別子類別名稱-車種", "當事者區分[類別]", "26.當事者區分(類別)"],
    "牌照種類": ["牌照種類名稱"],
    "受傷程度": ["受傷程度名稱", "受傷程度", "22.受傷程度"],
    "主要傷處": ["主要傷處名稱", "主要傷處", "23.主要傷處"],
    "保護裝備": ["保護裝備名稱", "保護裝備", "24.保護裝備"],
    "肇因": ["肇因研判子類別名稱-個別", "初步分析研判子類別-個別", "34.初步分析研判子類別-個別"],
}

def create_reverse_mapping(column_mapping: Dict[str, List[str]]) -> Dict[str, str]:
    """建立反向映射: 原始欄位名 -> 標準欄位名"""
    reverse_map = {}
    for standard_name, variant_names in column_mapping.items():
        for variant in variant_names:
            reverse_map[variant] = standard_name
    return reverse_map

def standardize_record(record: dict, reverse_mapping: Dict[str, str]) -> dict:
    """標準化單筆記錄的欄位名稱"""
    standardized = {}
    for old_col, value in record.items():
        # 查找標準欄位名稱
        standard_col = reverse_mapping.get(old_col, old_col)
        standardized[standard_col] = value
    return standardized

def standardize_json_file(
    input_path: Path,
    output_path: Path,
    column_mapping: Dict[str, List[str]],
    dry_run: bool = False
) -> dict:
    """標準化單個 JSON 檔案"""
    
    # 讀取原始檔案
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if 'data' not in data or not isinstance(data['data'], list):
        return {"status": "skip", "reason": "Invalid format"}
    
    # 建立反向映射
    reverse_mapping = create_reverse_mapping(column_mapping)
    
    # 統計資訊
    original_columns = set()
    standardized_columns = set()
    changed_columns = {}
    
    if len(data['data']) > 0:
        original_columns = set(data['data'][0].keys())
    
    # 標準化所有記錄
    standardized_data = []
    for record in data['data']:
        std_record = standardize_record(record, reverse_mapping)
        standardized_data.append(std_record)
        if len(standardized_columns) == 0:
            standardized_columns = set(std_record.keys())
    
    # 記錄變更
    for old_col in original_columns:
        new_col = reverse_mapping.get(old_col, old_col)
        if old_col != new_col:
            changed_columns[old_col] = new_col
    
    # 建立輸出資料
    output_data = {
        "contentType": data.get("contentType"),
        "isImage": data.get("isImage"),
        "size": data.get("size"),
        "data": standardized_data
    }
    
    # 寫入檔案 (如果不是 dry run)
    if not dry_run:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=4)
    
    return {
        "status": "success",
        "original_columns": len(original_columns),
        "standardized_columns": len(standardized_columns),
        "changed_columns": changed_columns,
        "records": len(standardized_data)
    }

def standardize_dataset(
    dataset_path: Path,
    output_base_path: Path,
    column_mapping: Dict[str, List[str]],
    dry_run: bool = True
):
    """標準化整個資料集"""
    
    print(f"\n{'='*100}")
    print(f"處理資料集: {dataset_path.name}")
    print(f"{'='*100}\n")
    
    results = {}
    
    for json_file in sorted(dataset_path.glob("*.json")):
        output_path = output_base_path / dataset_path.name / json_file.name
        
        result = standardize_json_file(
            json_file,
            output_path,
            column_mapping,
            dry_run=dry_run
        )
        
        results[json_file.name] = result
        
        print(f"檔案: {json_file.name}")
        print(f"  狀態: {result['status']}")
        if result['status'] == 'success':
            print(f"  記錄數: {result['records']}")
            print(f"  原始欄位數: {result['original_columns']}")
            print(f"  標準化欄位數: {result['standardized_columns']}")
            if result['changed_columns']:
                print(f"  變更的欄位:")
                for old_col, new_col in result['changed_columns'].items():
                    print(f"    {old_col} → {new_col}")
        print()
    
    return results

def main():
    base_path = Path(r"c:\Users\USCC\Desktop\論文\dataset")
    output_base = Path(r"c:\Users\USCC\Desktop\論文\dataset_standardized")
    
    print("="*100)
    print("資料集欄位標準化工具")
    print("="*100)
    print("\n此工具將統一所有資料集的欄位名稱\n")
    
    # 先執行 dry run 顯示變更
    print("\n【預覽模式】檢查將要進行的變更...\n")
    
    datasets = {
        "臺南市道路交通事故原因傷亡統計": CASUALTY_COLUMN_MAPPING,
        "臺南市道路交通事故當事者區分統計": PARTY_COLUMN_MAPPING,
    }
    
    all_results = {}
    
    for dataset_name, mapping in datasets.items():
        dataset_path = base_path / dataset_name
        results = standardize_dataset(
            dataset_path,
            output_base,
            mapping,
            dry_run=True
        )
        all_results[dataset_name] = results
    
    # 詢問是否執行
    print("\n" + "="*100)
    print("預覽完成!")
    print("="*100)
    print(f"\n標準化後的檔案將儲存到: {output_base}")
    
    response = input("\n是否要執行標準化? (yes/no): ").strip().lower()
    
    if response in ['yes', 'y']:
        print("\n開始執行標準化...\n")
        
        for dataset_name, mapping in datasets.items():
            dataset_path = base_path / dataset_name
            results = standardize_dataset(
                dataset_path,
                output_base,
                mapping,
                dry_run=False
            )
        
        print("\n" + "="*100)
        print("標準化完成!")
        print("="*100)
        print(f"\n標準化後的檔案已儲存到: {output_base}")
        print("\n建議:")
        print("1. 檢查標準化後的檔案")
        print("2. 確認資料完整性")
        print("3. 如果確認無誤,可以將原始檔案備份後,使用標準化版本")
    else:
        print("\n已取消執行")

if __name__ == "__main__":
    main()
