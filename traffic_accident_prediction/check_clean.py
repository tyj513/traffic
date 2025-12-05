import sys
sys.path.insert(0, './src')
from data_preprocessing import DataPreprocessor
import pandas as pd

preprocessor = DataPreprocessor()

cause_path = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故原因傷亡統計'
party_path = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故當事者區分統計'

df = preprocessor.load_data(cause_path, party_path)
print(f'合併後: {len(df)} 筆')
print()

# 清洗前的檢查
required_columns = ['受傷程度名稱名稱', '年齡', '性別', '車種大類', '發生地點']
print('清洗前各欄位空值統計:')
for col in required_columns:
    if col in df.columns:
        null_count = df[col].isnull().sum()
        print(f'  {col}: {null_count} 個空值')

# 執行清洗
df_clean = preprocessor.clean_data(df)
print(f'\n清洗後: {len(df_clean)} 筆')
print(f'移除: {len(df) - len(df_clean)} 筆')

# 檢查是哪個條件導致刪除
print('\n逐步檢查清洗條件:')
df_test = df.copy()

# 1. 移除空值
print(f'1. 原始資料: {len(df_test)} 筆')
df_test = df_test.dropna(subset=['受傷程度名稱名稱', '年齡', '性別', '車種大類'])
print(f'   移除空值後: {len(df_test)} 筆')

# 2. 年齡範圍
invalid_age = (df_test['年齡'] < 0) | (df_test['年齡'] > 120)
print(f'2. 無效年齡數量: {invalid_age.sum()} 筆')
df_test = df_test[~invalid_age]
print(f'   移除無效年齡後: {len(df_test)} 筆')

# 3. 異常值
print(f'3. 檢查其他異常值...')
print(f'   年齡範圍: {df_test[\"年齡\"].min()} - {df_test[\"年齡\"].max()}')
if '車種大類' in df_test.columns:
    print(f'   車種大類唯一值數量: {df_test[\"車種大類\"].nunique()}')
    print(f'   車種大類範例: {df_test[\"車種大類\"].unique()[:5].tolist()}')
