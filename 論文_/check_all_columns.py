"""
檢查數據集所有可用欄位
"""
import json
import os

data_dir = r'c:\Users\USCC\Desktop\論文\dataset'

print("="*80)
print("數據集欄位完整檢查")
print("="*80)

# 檢查當事者區分統計
print("\n【當事者區分統計】可用欄位:")
print("-"*80)
party_file = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計', '111_after.json')
with open(party_file, 'r', encoding='utf-8') as f:
    data = json.load(f)
    if 'data' in data and len(data['data']) > 0:
        sample = data['data'][0]
        for i, (key, value) in enumerate(sample.items(), 1):
            print(f"{i:2d}. {key:40s} = {value}")

# 檢查原因傷亡統計
print("\n" + "="*80)
print("【原因傷亡統計】可用欄位:")
print("-"*80)
cause_file = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計', '111_after.json')
with open(cause_file, 'r', encoding='utf-8') as f:
    data = json.load(f)
    if 'data' in data and len(data['data']) > 0:
        sample = data['data'][0]
        for i, (key, value) in enumerate(sample.items(), 1):
            print(f"{i:2d}. {key:40s} = {value}")

# 比對不同年份的欄位是否一致
print("\n" + "="*80)
print("【欄位一致性檢查】不同年份的欄位名稱")
print("-"*80)

years_to_check = ['110_after', '111_after', '112_after', '113_after']
all_columns = {}

for year in years_to_check:
    # 當事者
    party_file = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計', f'{year}.json')
    if os.path.exists(party_file):
        with open(party_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data and len(data['data']) > 0:
                cols = list(data['data'][0].keys())
                all_columns[f'當事者_{year}'] = cols

    # 原因傷亡
    cause_file = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計', f'{year}.json')
    if os.path.exists(cause_file):
        with open(cause_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data and len(data['data']) > 0:
                cols = list(data['data'][0].keys())
                all_columns[f'原因_{year}'] = cols

# 找出共同欄位
print("\n當事者區分統計 - 所有年份共同欄位:")
party_cols_sets = [set(v) for k, v in all_columns.items() if k.startswith('當事者')]
if party_cols_sets:
    common_party = set.intersection(*party_cols_sets)
    for col in sorted(common_party):
        print(f"  - {col}")

print(f"\n共 {len(common_party)} 個共同欄位")

print("\n原因傷亡統計 - 所有年份共同欄位:")
cause_cols_sets = [set(v) for k, v in all_columns.items() if k.startswith('原因')]
if cause_cols_sets:
    common_cause = set.intersection(*cause_cols_sets)
    for col in sorted(common_cause):
        print(f"  - {col}")

print(f"\n共 {len(common_cause)} 個共同欄位")

# 檢查欄位名稱的變化
print("\n" + "="*80)
print("【欄位名稱變化】")
print("-"*80)
print("\n注意: 111年後部分欄位名稱格式改變!")
print("例如:")
print("  110: '發生時間' vs 111: '發生時間'")
print("  110: '天候名稱' vs 111: '天候名稱'")
print("  110: '速限-第1當事者' vs 111: '速限-第1當事者'")
