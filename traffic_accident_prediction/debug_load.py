import sys
import os

# 加入專案路徑
sys.path.insert(0, '.')

from src.data_preprocessing import DataPreprocessor
import pandas as pd

print('=== 測試資料載入 ===')
print()

# 檢查資料夾是否存在
data_dir = r'C:\Users\USCC\Desktop\論文\dataset_standardized'
print(f'資料夾: {data_dir}')
print(f'資料夾存在: {os.path.exists(data_dir)}')
print()

# 建立預處理器
dp = DataPreprocessor()
dp.data_dir = data_dir

# 載入資料
print('開始載入資料...')
try:
    df = dp.load_data()
    print(f' 載入成功! 共 {len(df)} 筆資料')
    print(f'欄位數: {len(df.columns)}')
    print(f'前 5 個欄位: {list(df.columns)[:5]}')
    print()
    
    if len(df) > 0:
        print('第一筆資料範例:')
        print(df.iloc[0])
    else:
        print('警告: 資料為空!')
except Exception as e:
    print(f' 載入失敗: {e}')
    import traceback
    traceback.print_exc()
