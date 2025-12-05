"""
交通事故嚴重性預測 - 快速執行版本
簡化的執行腳本，適合快速測試
"""

from accident_severity_prediction import AccidentSeverityPredictor

def main():
    print("="*80)
    print("交通事故嚴重性預測系統 - 快速執行")
    print("="*80)
    
    # 數據目錄
    data_dir = r"c:\Users\USCC\Desktop\論文\dataset"
    
    # 創建預測器並執行完整流程
    predictor = AccidentSeverityPredictor(data_dir)
    results = predictor.run_full_pipeline()
    
    print("\n執行完成！請查看生成的圖表和CSV文件。")

if __name__ == "__main__":
    main()
