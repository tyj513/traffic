import sys
import os

# 加入專案路徑
sys.path.insert(0, '.')
sys.path.insert(0, './src')

from data_preprocessing import DataPreprocessor
import pandas as pd

print('=== 測試資料載入與預處理 ===')
print()

# 設定路徑
CAUSE_INJURY_PATH = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故原因傷亡統計'
PARTY_PATH = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故當事者區分統計'

print(f'原因傷亡資料夾: {CAUSE_INJURY_PATH}')
print(f'存在: {os.path.exists(CAUSE_INJURY_PATH)}')
print()
print(f'當事者資料夾: {PARTY_PATH}')
print(f'存在: {os.path.exists(PARTY_PATH)}')
print()

# 建立預處理器並載入資料
print('開始預處理資料...')
try:
    preprocessor = DataPreprocessor()
    df, feature_cols, target_col = preprocessor.prepare_data(
        CAUSE_INJURY_PATH,
        PARTY_PATH
    )
    
    print(f' 預處理成功!')
    print(f'總資料筆數: {len(df)}')
    print(f'特徵數量: {len(feature_cols)}')
    print(f'目標欄位: {target_col}')
    print()
    
    if len(df) > 0:
        print(f'前 10 個特徵欄位: {feature_cols[:10]}')
        print()
        print(f'目標變數分布:')
        print(df[target_col].value_counts())
    else:
        print(' 警告: 預處理後資料為空!')
        
except Exception as e:
    print(f' 預處理失敗: {e}')
    import traceback
    traceback.print_exc()
