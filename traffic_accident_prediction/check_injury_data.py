import json
import pandas as pd

# 檢查原因傷亡統計
files = ['110_after.json', '111_after.json', '112_after.json', '113_after.json']
all_data = []
base_path = 'c:/Users/USCC/Desktop/論文/dataset_standardized/臺南市道路交通事故原因傷亡統計/'

for f in files:
    data = json.load(open(base_path + f, encoding='utf-8'))
    all_data.extend(data['data'])

df = pd.DataFrame(all_data)
print('原因傷亡統計欄位:')
print(list(df.columns))

print('\n死亡相關欄位:')
death_cols = [c for c in df.columns if '死亡' in c or '傷' in c]
print(death_cols)

for col in death_cols[:5]:
    print(f'\n{col}:')
    print(df[col].value_counts()[:10])
