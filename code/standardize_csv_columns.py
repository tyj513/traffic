"""
CSV 資料集欄位標準化腳本
將所有 CSV 檔案的欄位名稱統一為標準格式
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List
import logging

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ===== 原因傷亡統計 欄位映射表 =====
CASUALTY_COLUMN_MAPPING = {
    # 標準名稱: [可能的變體名稱]
    "案件編號": ["案件編號", "總編號[案件編號]", "總編號(案件編號)", "總編號[案件編號]"],
    "序號": ["Seq"],
    "發生日期": ["發生日期"],
    "發生時間": ["發生時間", "1.發生時間"],
    "GPS經度": ["GPS經度"],
    "GPS緯度": ["GPS緯度"],
    "案件類別": ["案件類別", "案件類別名稱"],
    "地址類型": ["地址類型", "地址類型名稱"],
    "發生地點": ["發生縣市名稱", "2.發生縣市", "發生地點"],
    "24小時死亡人數": ["24小時內死亡人數", "3-1.24小時內死亡人數", "24小時死亡人數"],
    "2-30日死亡人數": ["2-30日內死亡人數", "3-2.2-30日內死亡人數", "2-30日死亡人數"],
    "受傷人數": ["受傷人數", "3-2.受傷人數"],
    "天候": ["天候名稱", "4.天候", "天候"],
    "道路照明": ["道路照明設備", "道路照明設備(11207新增)", "5.道路照明設備[11207新增]", "道路照明"],
    "速限": ["速限-第1當事者", "7.速限(第1當事者)", "7.速限[第1當事者]", "速限"],
    "道路型態": ["道路型態大類別名稱", "8.道路型態", "道路型態"],
    "事故位置": ["事故位置大類別名稱", "9.事故位置", "事故位置"],
    "號誌種類": ["號誌-號誌種類名稱", "12-1.號誌-號誌種類", "號誌種類"],
    "事故類型": ["事故類型及型態", "事故類型及型態大類別名稱", "15.事故類型及型態", "事故類型"],
    "肇事原因": ["肇因研判子類別名稱-主要", "34.初步分析研判子類別-主要", "肇事原因"],
}

# ===== 當事者區分統計 欄位映射表 =====
PARTY_COLUMN_MAPPING = {
    # 標準名稱: [可能的變體名稱]
    "案件編號": ["案件編號", "總編號[案件編號]", "總編號(案件編號)"],
    "序號": ["Seq"],
    "當事者順位": ["當事者順位"],
    "案件類別": ["案件類別"],
    "國籍": ["國籍"],
    "性別": ["當事者屬性別名稱", "當事者屬[性]別", "17.當事者屬(性)別", "性別"],
    "性別代碼": ["當事者屬性別代碼"],
    "年齡": ["當事者事故發生時年齡", "年齡"],
    "車種大類": ["當事者區分類別大類別名稱-車種", "當事者區分[大類別]", "26.當事者區分(大類別)", "車種大類"],
    "車種小類": ["當事者區分類別子類別名稱-車種", "當事者區分[類別]", "26.當事者區分(類別)", "車種小類"],
    "牌照種類": ["牌照種類名稱", "牌照種類"],
    "受傷程度": ["受傷程度名稱", "受傷程度", "22.受傷程度"],
    "主要傷處": ["主要傷處名稱", "主要傷處", "23.主要傷處"],
    "保護裝備": ["保護裝備名稱", "保護裝備", "24.保護裝備"],
    "肇因": ["肇因研判子類別名稱-個別", "初步分析研判子類別-個別", "34.初步分析研判子類別-個別", "肇因"],
}

def create_reverse_mapping(column_mapping: Dict[str, List[str]]) -> Dict[str, str]:
    """建立反向映射: 原始欄位名 -> 標準欄位名"""
    reverse_map = {}
    for standard_name, variant_names in column_mapping.items():
        for variant in variant_names:
            reverse_map[variant] = standard_name
    return reverse_map

def standardize_csv_file(
    input_path: Path,
    output_path: Path,
    column_mapping: Dict[str, List[str]],
    dry_run: bool = False
) -> dict:
    """標準化單個 CSV 檔案"""
    
    try:
        # 讀取 CSV 檔案,處理 BOM 字元
        df = pd.read_csv(input_path, encoding='utf-8-sig')
        
        # 建立反向映射
        reverse_mapping = create_reverse_mapping(column_mapping)
        
        # 記錄原始欄位
        original_columns = df.columns.tolist()
        
        # 標準化欄位名稱
        renamed_columns = {}
        for col in original_columns:
            # 移除可能的 BOM 字元和前後空白
            clean_col = col.strip()
            if clean_col in reverse_mapping:
                new_col = reverse_mapping[clean_col]
                if clean_col != new_col:
                    renamed_columns[col] = new_col
        
        # 執行重新命名
        if renamed_columns:
            df.rename(columns=renamed_columns, inplace=True)
        
        # 取得標準化後的欄位
        standardized_columns = df.columns.tolist()
        
        # 寫入檔案 (如果不是 dry run)
        if not dry_run:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
        
        return {
            "status": "success",
            "original_columns": len(original_columns),
            "standardized_columns": len(standardized_columns),
            "renamed_columns": renamed_columns,
            "records": len(df)
        }
    
    except Exception as e:
        logger.error(f"處理檔案 {input_path.name} 時發生錯誤: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }

def standardize_dataset(
    dataset_path: Path,
    output_base_path: Path,
    column_mapping: Dict[str, List[str]],
    dry_run: bool = True
):
    """標準化整個資料集"""
    
    logger.info(f"\n{'='*100}")
    logger.info(f"處理資料集: {dataset_path.name}")
    logger.info(f"{'='*100}\n")
    
    results = {}
    
    for csv_file in sorted(dataset_path.glob("*.csv")):
        output_path = output_base_path / dataset_path.name / csv_file.name
        
        result = standardize_csv_file(
            csv_file,
            output_path,
            column_mapping,
            dry_run=dry_run
        )
        
        results[csv_file.name] = result
        
        logger.info(f"檔案: {csv_file.name}")
        logger.info(f"  狀態: {result['status']}")
        if result['status'] == 'success':
            logger.info(f"  記錄數: {result['records']}")
            logger.info(f"  原始欄位數: {result['original_columns']}")
            logger.info(f"  標準化欄位數: {result['standardized_columns']}")
            if result['renamed_columns']:
                logger.info(f"  變更的欄位:")
                for old_col, new_col in result['renamed_columns'].items():
                    logger.info(f"    {old_col} → {new_col}")
            else:
                logger.info(f"  無需變更欄位")
        elif result['status'] == 'error':
            logger.error(f"  錯誤: {result['error']}")
        logger.info("")
    
    return results

def generate_summary_report(all_results: dict, output_path: Path):
    """產生摘要報告"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("="*100 + "\n")
        f.write("CSV 欄位標準化摘要報告\n")
        f.write("="*100 + "\n\n")
        
        for dataset_name, results in all_results.items():
            f.write(f"\n資料集: {dataset_name}\n")
            f.write("-"*100 + "\n\n")
            
            total_files = len(results)
            success_files = sum(1 for r in results.values() if r['status'] == 'success')
            error_files = sum(1 for r in results.values() if r['status'] == 'error')
            
            f.write(f"檔案總數: {total_files}\n")
            f.write(f"成功處理: {success_files}\n")
            f.write(f"處理失敗: {error_files}\n\n")
            
            # 統計所有變更的欄位
            all_renamed = {}
            for file_name, result in results.items():
                if result['status'] == 'success' and result['renamed_columns']:
                    for old_col, new_col in result['renamed_columns'].items():
                        if old_col not in all_renamed:
                            all_renamed[old_col] = new_col
            
            if all_renamed:
                f.write("欄位變更彙整:\n")
                for old_col, new_col in sorted(all_renamed.items()):
                    f.write(f"  {old_col} → {new_col}\n")
            else:
                f.write("無欄位變更\n")
            
            f.write("\n" + "="*100 + "\n")

def main():
    base_path = Path(r"c:\Users\USCC\Desktop\論文\dataset_csv")
    output_base = Path(r"c:\Users\USCC\Desktop\論文\dataset_csv_standardized")
    
    print("="*100)
    print("CSV 資料集欄位標準化工具")
    print("="*100)
    print("\n此工具將統一所有 CSV 資料集的欄位名稱\n")
    
    # 先執行 dry run 顯示變更
    print("\n【預覽模式】檢查將要進行的變更...\n")
    
    datasets = {
        "臺南市道路交通事故原因傷亡統計": CASUALTY_COLUMN_MAPPING,
        "臺南市道路交通事故當事者區分統計": PARTY_COLUMN_MAPPING,
    }
    
    all_results = {}
    
    for dataset_name, mapping in datasets.items():
        dataset_path = base_path / dataset_name
        if not dataset_path.exists():
            logger.warning(f"資料集路徑不存在: {dataset_path}")
            continue
            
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
        
        all_results = {}
        for dataset_name, mapping in datasets.items():
            dataset_path = base_path / dataset_name
            if not dataset_path.exists():
                continue
                
            results = standardize_dataset(
                dataset_path,
                output_base,
                mapping,
                dry_run=False
            )
            all_results[dataset_name] = results
        
        # 產生摘要報告
        report_path = output_base / "standardization_report.txt"
        generate_summary_report(all_results, report_path)
        
        print("\n" + "="*100)
        print("標準化完成!")
        print("="*100)
        print(f"\n標準化後的檔案已儲存到: {output_base}")
        print(f"摘要報告已儲存到: {report_path}")
        print("\n建議:")
        print("1. 檢查標準化後的檔案")
        print("2. 確認資料完整性")
        print("3. 查看摘要報告了解所有變更")
        print("4. 如果確認無誤,可以將原始檔案備份後,使用標準化版本")
    else:
        print("\n已取消執行")

if __name__ == "__main__":
    main()
