import pandas as pd
import json
import os

data_dir = r'c:\Users\USCC\Desktop\論文\dataset'

# 載入原因傷亡統計
cause_data = []
cause_dir = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計')
for year in ['110', '111', '112', '113', '114']:
    for period in ['before', 'after']:
        file_path = os.path.join(cause_dir, f'{year}_{period}.json')
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'data' in data:
                    cause_data.extend(data['data'])

df_cause = pd.DataFrame(cause_data)

# 載入當事者區分統計
party_data = []
party_dir = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計')
for year in ['110', '111', '112', '113', '114']:
    for period in ['before', 'after']:
        file_path = os.path.join(party_dir, f'{year}_{period}.json')
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'data' in data:
                    party_data.extend(data['data'])

df_party = pd.DataFrame(party_data)

print("="*60)
print("數據統計")
print("="*60)
print(f"原因傷亡統計: {len(df_cause):,} 筆")
print(f"  - 唯一案件編號: {df_cause['案件編號'].nunique():,} 個")
print(f"\n當事者區分統計: {len(df_party):,} 筆")
print(f"  - 唯一案件編號: {df_party['案件編號'].nunique():,} 個")

# 合併
df_merged = pd.merge(df_party, df_cause, on='案件編號', how='left')
print(f"\n合併後 (left join): {len(df_merged):,} 筆")

# 檢查為何數字這麼大
print(f"\n可能的原因:")
print(f"  - 一個案件可能有多個當事者")
print(f"  - 每個當事者都會與案件資料合併")
print(f"  - 預期筆數 ≈ 當事者數量 = {len(df_party):,}")

# 檢查缺失值
print(f"\n缺失值統計:")
print(df_merged.isna().sum())

# 刪除缺失值
df_cleaned = df_merged.dropna()
print(f"\n刪除缺失值後: {len(df_cleaned):,} 筆")
print(f"刪除比例: {(1 - len(df_cleaned)/len(df_merged))*100:.2f}%")
