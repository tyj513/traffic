"""
數據檢查工具
用於檢查交通事故數據的完整性和統計資訊
"""

import os
import json
import pandas as pd
from collections import Counter

def check_data_files(data_dir):
    """檢查數據檔案"""
    print("="*80)
    print("數據檔案檢查")
    print("="*80)
    
    # 檢查原因傷亡統計
    cause_dir = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計')
    party_dir = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計')
    
    results = {
        'cause_files': [],
        'party_files': [],
        'missing_files': []
    }
    
    # 預期的檔案
    years = ['110', '111', '112', '113', '114']
    periods = ['before', 'after']
    
    print(f"\n檢查目錄: {data_dir}")
    
    # 檢查原因傷亡統計檔案
    print(f"\n1. 原因傷亡統計 ({cause_dir})")
    if os.path.exists(cause_dir):
        for year in years:
            for period in periods:
                filename = f"{year}_{period}.json"
                filepath = os.path.join(cause_dir, filename)
                if os.path.exists(filepath):
                    size = os.path.getsize(filepath) / 1024  # KB
                    results['cause_files'].append(filename)
                    print(f"  ✓ {filename} ({size:.2f} KB)")
                else:
                    results['missing_files'].append(f"原因傷亡/{filename}")
                    print(f"  ✗ {filename} (缺失)")
    else:
        print(f"  ✗ 目錄不存在")
    
    # 檢查當事者區分統計檔案
    print(f"\n2. 當事者區分統計 ({party_dir})")
    if os.path.exists(party_dir):
        for year in years:
            for period in periods:
                filename = f"{year}_{period}.json"
                filepath = os.path.join(party_dir, filename)
                if os.path.exists(filepath):
                    size = os.path.getsize(filepath) / 1024  # KB
                    results['party_files'].append(filename)
                    print(f"  ✓ {filename} ({size:.2f} KB)")
                else:
                    results['missing_files'].append(f"當事者區分/{filename}")
                    print(f"  ✗ {filename} (缺失)")
    else:
        print(f"  ✗ 目錄不存在")
    
    # 總結
    print(f"\n總結:")
    print(f"  原因傷亡統計檔案: {len(results['cause_files'])}/10")
    print(f"  當事者區分統計檔案: {len(results['party_files'])}/10")
    print(f"  缺失檔案: {len(results['missing_files'])}")
    
    if results['missing_files']:
        print(f"\n缺失檔案列表:")
        for f in results['missing_files']:
            print(f"  - {f}")
    
    return results


def analyze_data_structure(data_dir):
    """分析數據結構"""
    print("\n" + "="*80)
    print("數據結構分析")
    print("="*80)
    
    # 載入一個範例檔案
    cause_file = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計', '110_after.json')
    party_file = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計', '110_after.json')
    
    if os.path.exists(cause_file):
        print("\n原因傷亡統計欄位:")
        with open(cause_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data and len(data['data']) > 0:
                sample = data['data'][0]
                for i, key in enumerate(sample.keys(), 1):
                    print(f"  {i:2d}. {key}")
    
    if os.path.exists(party_file):
        print("\n當事者區分統計欄位:")
        with open(party_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if 'data' in data and len(data['data']) > 0:
                sample = data['data'][0]
                for i, key in enumerate(sample.keys(), 1):
                    print(f"  {i:2d}. {key}")


def analyze_data_statistics(data_dir):
    """分析數據統計資訊"""
    print("\n" + "="*80)
    print("數據統計分析")
    print("="*80)
    
    # 載入所有數據
    cause_data = []
    party_data = []
    
    cause_dir = os.path.join(data_dir, '臺南市道路交通事故原因傷亡統計')
    party_dir = os.path.join(data_dir, '臺南市道路交通事故當事者區分統計')
    
    years = ['110', '111', '112', '113', '114']
    
    for year in years:
        for period in ['before', 'after']:
            # 原因傷亡統計
            cause_file = os.path.join(cause_dir, f'{year}_{period}.json')
            if os.path.exists(cause_file):
                with open(cause_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'data' in data:
                        cause_data.extend(data['data'])
            
            # 當事者區分統計
            party_file = os.path.join(party_dir, f'{year}_{period}.json')
            if os.path.exists(party_file):
                with open(party_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'data' in data:
                        party_data.extend(data['data'])
    
    print(f"\n總資料筆數:")
    print(f"  原因傷亡統計: {len(cause_data):,} 筆")
    print(f"  當事者區分統計: {len(party_data):,} 筆")
    
    if party_data:
        df_party = pd.DataFrame(party_data)
        
        # 受傷程度名稱分布
        if '受傷程度名稱名稱' in df_party.columns:
            print(f"\n受傷程度名稱分布:")
            injury_dist = df_party['受傷程度名稱名稱'].value_counts()
            total = len(df_party)
            for injury, count in injury_dist.items():
                percentage = (count / total) * 100
                print(f"  {injury}: {count:,} 筆 ({percentage:.2f}%)")
        
        # 車種分布
        if '當事者區分類別大類別名稱-車種' in df_party.columns:
            print(f"\n車種分布 (前10名):")
            vehicle_dist = df_party['當事者區分類別大類別名稱-車種'].value_counts().head(10)
            for vehicle, count in vehicle_dist.items():
                percentage = (count / len(df_party)) * 100
                print(f"  {vehicle}: {count:,} 筆 ({percentage:.2f}%)")
        
        # 性別分布
        if '當事者屬性別名稱' in df_party.columns:
            print(f"\n性別分布:")
            gender_dist = df_party['當事者屬性別名稱'].value_counts()
            for gender, count in gender_dist.items():
                percentage = (count / len(df_party)) * 100
                print(f"  {gender}: {count:,} 筆 ({percentage:.2f}%)")
    
    if cause_data:
        df_cause = pd.DataFrame(cause_data)
        
        # 天氣分布
        if '天候名稱' in df_cause.columns:
            print(f"\n天氣分布:")
            weather_dist = df_cause['天候名稱'].value_counts()
            for weather, count in weather_dist.items():
                percentage = (count / len(df_cause)) * 100
                print(f"  {weather}: {count:,} 筆 ({percentage:.2f}%)")
        
        # 事故位置分布
        if '事故位置大類別名稱' in df_cause.columns:
            print(f"\n事故位置分布:")
            location_dist = df_cause['事故位置大類別名稱'].value_counts()
            for location, count in location_dist.items():
                percentage = (count / len(df_cause)) * 100
                print(f"  {location}: {count:,} 筆 ({percentage:.2f}%)")


def main():
    """主程序"""
    data_dir = r"c:\Users\USCC\Desktop\論文\dataset"
    
    print("\n交通事故數據檢查工具\n")
    
    # 1. 檢查檔案
    check_data_files(data_dir)
    
    # 2. 分析數據結構
    analyze_data_structure(data_dir)
    
    # 3. 統計分析
    analyze_data_statistics(data_dir)
    
    print("\n" + "="*80)
    print("檢查完成")
    print("="*80)


if __name__ == "__main__":
    main()
