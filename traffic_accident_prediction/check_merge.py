import sys
sys.path.insert(0, './src')
from data_preprocessing import DataPreprocessor
import pandas as pd

preprocessor = DataPreprocessor()

# 只載入資料,不做清洗
cause_path = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故原因傷亡統計'
party_path = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故當事者區分統計'

df = preprocessor.load_data(cause_path, party_path)
print(f'合併後資料: {len(df)} 筆')
print(f'欄位: {list(df.columns)}')
print()
print('檢查關鍵欄位的空值:')
for col in ['受傷程度名稱名稱', '年齡', '性別', '車種大類', '發生地點']:
    if col in df.columns:
        null_count = df[col].isnull().sum()
        print(f'  {col}: {null_count} 個空值 ({null_count/len(df)*100:.1f}%)')
    else:
        print(f'  {col}: 欄位不存在')
