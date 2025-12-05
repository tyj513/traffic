"""
分析死亡案件在兩個數據集中的分布情況
"""

import json
import os
import pandas as pd

data_dir = r"c:\Users\USCC\Desktop\論文\dataset"

print("="*80)
print("死亡案件分析報告")
print("="*80)

# === 分析原因傷亡統計中的死亡案件 ===
print("\n【原因傷亡統計】死亡案件分析:")
cause_dir = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計')
cause_death_cases = []

for file in os.listdir(cause_dir):
    if file.endswith('.json'):
        with open(os.path.join(cause_dir, file), 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data:
                for record in data['data']:
                    # 檢查111年後的格式
                    death_count = record.get('3-1.24小時內死亡人數', '0')
                    if death_count != '0' and death_count != 0:
                        # 處理不同的案件編號欄位名稱
                        case_id = record.get('案件編號') or record.get('案件編號')
                        cause_death_cases.append({
                            '來源文件': file,
                            '案件編號': case_id,
                            '死亡人數': death_count,
                            '受傷人數': record.get('受傷人數', record.get('3-2.受傷人數', 'N/A')),
                            '發生日期': record.get('發生日期'),
                            '發生時間': record.get('發生時間', record.get('1.發生時間', 'N/A')),
                            '發生縣市': record.get('發生縣市名稱', 'N/A')
                        })

df_cause_death = pd.DataFrame(cause_death_cases)
print(f"\n原因傷亡統計中有死亡的案件數: {len(df_cause_death)} 件")
print(f"不重複案件編號數: {df_cause_death['案件編號'].nunique()} 件")
print(f"\n按文件分布:")
print(df_cause_death['來源文件'].value_counts())

# === 分析當事者區分統計中的死亡記錄 ===
print("\n" + "="*80)
print("【當事者區分統計】死亡記錄分析:")
party_dir = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計')
party_death_records = []

for file in os.listdir(party_dir):
    if file.endswith('.json'):
        with open(os.path.join(party_dir, file), 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data:
                for record in data['data']:
                    injury = record.get('受傷程度名稱名稱', '')
                    if '死亡' in str(injury):
                        party_death_records.append({
                            '來源文件': file,
                            '案件編號': record.get('案件編號'),
                            '受傷程度名稱': injury,
                            '當事者順位': record.get('當事者順位', 'N/A'),
                            '性別': record.get('當事者屬性別名稱', 'N/A'),
                            '年齡': record.get('當事者事故發生時年齡', 'N/A'),
                            '車種': record.get('當事者區分類別大類別名稱-車種', 'N/A')
                        })

df_party_death = pd.DataFrame(party_death_records)
print(f"\n當事者區分統計中死亡記錄數: {len(df_party_death)} 筆")
print(f"不重複案件編號數: {df_party_death['案件編號'].nunique()} 件")
print(f"\n按文件分布:")
print(df_party_death['來源文件'].value_counts())

# === 比對兩個數據集 ===
print("\n" + "="*80)
print("【數據比對】")

if len(df_cause_death) > 0 and len(df_party_death) > 0:
    cause_case_ids = set(df_cause_death['案件編號'].unique())
    party_case_ids = set(df_party_death['案件編號'].unique())
    
    print(f"\n原因統計中的死亡案件ID: {len(cause_case_ids)} 件")
    print(f"當事者統計中的死亡案件ID: {len(party_case_ids)} 件")
    print(f"兩者共同的案件ID: {len(cause_case_ids & party_case_ids)} 件")
    print(f"只在原因統計的案件ID: {len(cause_case_ids - party_case_ids)} 件")
    print(f"只在當事者統計的案件ID: {len(party_case_ids - cause_case_ids)} 件")
    
    # 顯示缺失的案件
    missing_in_party = cause_case_ids - party_case_ids
    if len(missing_in_party) > 0:
        print(f"\n❌ 只在原因統計中出現的死亡案件 (共{len(missing_in_party)}件):")
        missing_df = df_cause_death[df_cause_death['案件編號'].isin(missing_in_party)]
        for idx, row in missing_df.head(10).iterrows():
            print(f"  - {row['案件編號']} ({row['來源文件']}) 死亡{row['死亡人數']}人")
        if len(missing_in_party) > 10:
            print(f"  ... 還有 {len(missing_in_party)-10} 件")

# === 結論 ===
print("\n" + "="*80)
print("【結論】")
print("="*80)

if len(df_cause_death) > len(df_party_death):
    print(f"\n⚠️  數據不一致!")
    print(f"   原因統計顯示有 {len(cause_case_ids)} 件死亡案件")
    print(f"   但當事者統計只有 {len(party_case_ids)} 件有死亡記錄")
    print(f"   差異: {len(cause_case_ids) - len(party_case_ids)} 件")
    print(f"\n可能原因:")
    print("   1. 當事者數據集不完整 (部分死亡案件未收錄)")
    print("   2. 數據更新時間不同步")
    print("   3. 死亡認定標準在兩個統計中不一致")
    print(f"\n影響:")
    print(f"   - 合併後只能使用 {len(party_case_ids)} 件死亡案件訓練")
    print(f"   - 損失了 {len(cause_case_ids) - len(party_case_ids)} 件死亡案件資訊")
    print(f"   - 死亡類別樣本過少,無法有效訓練")

# 保存詳細報告
if len(df_cause_death) > 0:
    df_cause_death.to_csv('death_cases_cause.csv', index=False, encoding='utf-8-sig')
    print(f"\n原因統計死亡案件已保存至: death_cases_cause.csv")

if len(df_party_death) > 0:
    df_party_death.to_csv('death_records_party.csv', index=False, encoding='utf-8-sig')
    print(f"當事者統計死亡記錄已保存至: death_records_party.csv")
