import sys
import os
import json

sys.path.insert(0, './src')

from data_preprocessing import DataPreprocessor
import pandas as pd

# 測試單一檔案
file_path = r'C:\Users\USCC\Desktop\論文\dataset_standardized\臺南市道路交通事故原因傷亡統計\110_after.json'

print(f'讀取: {file_path}')
print()

with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)
    
if isinstance(data, dict) and 'data' in data:
    records = data['data']
else:
    records = data

print(f'記錄數: {len(records)}')
print()
print('第一筆記錄的所有欄位:')
if records:
    first = records[0]
    for key, value in first.items():
        print(f'  {key}: {value}')
    
    print()
    print('檢查特定欄位:')
    print(f'  受傷程度名稱名稱: {first.get(\"受傷程度名稱名稱\", \"欄位不存在\")}')
    print(f'  受傷程度: {first.get(\"受傷程度\", \"欄位不存在\")}')
